"""Independent finite checks of the exact mixed-return spectrum construction."""

import json

import numpy as np
from scipy.integrate import solve_ivp
from scipy.linalg import expm
from scipy.optimize import brentq


def bloch_endpoint(duration, angle):
    speed = angle / duration
    generator = np.array([[-2, -speed], [speed, 0]])
    rotating = expm(duration * generator) @ [0, 1]
    frame = np.array([[np.cos(angle), np.sin(angle)],
                      [-np.sin(angle), np.cos(angle)]])
    return frame @ rotating


def calibrated_swap(duration):
    lower = np.pi
    upper = lower + 2 * np.pi / duration
    assert bloch_endpoint(duration, lower)[0] > 0
    assert bloch_endpoint(duration, upper)[0] < 0
    angle = brentq(lambda value: bloch_endpoint(duration, value)[0],
                   lower, upper, xtol=1e-14)
    transverse, longitudinal = bloch_endpoint(duration, angle)
    failure = (1 + longitudinal) / 2
    assert abs(transverse) < 1e-12
    assert 0 < failure < 4 / duration
    return angle, failure


def gate_factors(eigenphases, basis):
    dimension = len(eigenphases)
    eigenvalues = np.exp(1j * (eigenphases - np.mean(eigenphases)))
    target = np.diag(eigenvalues)
    diagonal = np.ones(dimension, dtype=complex)
    for index in range(1, dimension):
        diagonal[index] = eigenvalues[index] * eigenvalues[index-1] * diagonal[index-1]
    first = np.diag(diagonal)
    second = np.roll(np.eye(dimension), 1, axis=0)
    third = second.T @ first.conj().T @ target
    residual = max(np.linalg.norm(first @ second @ third - target),
                   np.linalg.norm(first.conj().T @ second.conj().T
                                  @ third.conj().T - target))
    assert residual < 1e-12
    return [basis @ matrix @ basis.conj().T
            for matrix in [target, first, second, third]], float(residual)


def gate_stages(factors, first_level, second_level):
    dimension = len(factors[0])
    for gate in reversed(factors):
        yield first_level, second_level, gate
        yield first_level, second_level, np.eye(dimension)


def trace_distance(first, second):
    difference = first - second
    return float(np.linalg.svd(difference, compute_uv=False).sum() / 2)


def direct_stage(state, level_pair, gate, angle, duration):
    """Integrate a physical dressed jump with an inert reference."""
    first, second = level_pair
    block_size = len(gate)
    diagonal = np.eye(len(state), dtype=complex)
    off_diagonal = diagonal.copy()
    section_first = slice(first * block_size, (first + 1) * block_size)
    section_second = slice(second * block_size, (second + 1) * block_size)
    diagonal[section_second, section_second] = -np.eye(block_size)
    for section in (section_first, section_second):
        off_diagonal[section, section] = 0
    off_diagonal[section_first, section_second] = gate.conj().T
    off_diagonal[section_second, section_first] = gate
    active = np.zeros(len(state))
    active[section_first] = 1
    active[section_second] = 1
    diagonal -= np.diag(1 - active)
    off_diagonal -= np.diag(1 - active)
    idle = np.diag(1 - active)

    def derivative(time, vector):
        phase = angle * time / duration
        jump = np.cos(phase) * diagonal + np.sin(phase) * off_diagonal + idle
        density = vector.reshape(state.shape)
        return (jump @ density @ jump - density).reshape(-1)

    solution = solve_ivp(derivative, (0, duration), state.reshape(-1),
                         method="DOP853", rtol=1e-10, atol=2e-13)
    assert solution.success, solution.message
    return solution.y[:, -1].reshape(state.shape)


def check_schedule(eigenphases, basis, weights, pairs, duration, square_root=False):
    dimension = len(eigenphases)
    total_dimension = dimension**2
    count = len(weights)
    phase_scale = 0.5 if square_root else 1
    (target, *factors), residual = gate_factors(phase_scale * eigenphases, basis)
    if square_root:
        target = target @ target
    angle, failure = calibrated_swap(duration)
    bell = np.eye(dimension).reshape(-1) / np.sqrt(dimension)
    bell_density = np.outer(bell, bell)
    state = np.kron(np.diag(weights), bell_density).astype(complex)
    reduced_blocks = [weight * bell_density.copy() for weight in weights]
    stage_count = 0
    max_stage_residual = 0
    max_controller_residual = 0
    for first, second in pairs:
        for first, second, gate in gate_stages(factors, first, second):
            stage_count += 1
            full_gate = np.kron(gate, np.eye(dimension))
            state = direct_stage(state, (first, second), full_gate, angle, duration)
            old_first, old_second = reduced_blocks[first], reduced_blocks[second]
            reduced_blocks[first] = (failure * old_first + (1-failure)
                                     * full_gate.conj().T @ old_second @ full_gate)
            reduced_blocks[second] = (failure * old_second + (1-failure)
                                      * full_gate @ old_first @ full_gate.conj().T)
            diagonal = np.zeros_like(state)
            for index, block in enumerate(reduced_blocks):
                section = slice(index * total_dimension, (index + 1) * total_dimension)
                diagonal[section, section] = block
            max_stage_residual = max(max_stage_residual, trace_distance(state, diagonal))
            marginal = state.reshape(count, total_dimension, count, total_dimension)
            controller = marginal.trace(axis1=1, axis2=3)
            max_controller_residual = max(
                max_controller_residual,
                float(np.linalg.norm(controller - np.diag(weights))),
            )

    ideal_vector = np.kron(target, np.eye(dimension)) @ bell
    ideal_data = np.outer(ideal_vector, ideal_vector.conj())
    active_levels = {level for pair in pairs for level in pair}
    idle_weight = sum(weight for index, weight in enumerate(weights)
                      if index not in active_levels)
    direct_error = trace_distance(state, np.kron(np.diag(weights), ideal_data))
    error_bound = stage_count * failure + idle_weight * trace_distance(bell_density, ideal_data)
    assert max_stage_residual < 5e-9
    assert max_controller_residual < 5e-9
    assert direct_error <= error_bound + 5e-9
    reduced_data = state.reshape(count, total_dimension, count, total_dimension)
    reduced_data = reduced_data.trace(axis1=0, axis2=2)
    infidelity = 1 - float(np.trace(ideal_data @ reduced_data).real)
    if idle_weight:
        assert infidelity >= idle_weight * (1 - np.trace(ideal_data @ bell_density).real) - 5e-9
    return {
        "data_dimension": dimension,
        "controller_eigenvalues": weights,
        "stage_duration_at_unit_jump_strength": duration,
        "stages": stage_count,
        "factorization_residual": residual,
        "largest_stage_trace_distance": max_stage_residual,
        "largest_controller_marginal_residual": max_controller_residual,
        "reference_entangled_joint_half_trace_distance": direct_error,
        "reference_entangled_joint_upper_bound": error_bound,
        "data_choi_infidelity": infidelity,
        "idle_weight": idle_weight,
    }


def singleton_checks(rng):
    """Check determinant loss and a Choi error floor under noncommuting jumps."""
    observations = []
    for dimension in (2, 3, 5):
        data_identity = np.eye(dimension)
        channel = np.eye(dimension**2, dtype=complex)
        ideal = np.diag(np.exp(1j * rng.uniform(-np.pi, np.pi, dimension)))
        unitary_channel = np.kron(ideal.conj(), ideal)
        speed_budget = 0.0
        trace_budget = 0.0
        for duration in (0.04, 0.1, 0.24):
            matrix = rng.normal(size=(dimension, dimension))
            matrix = matrix + 1j * rng.normal(size=matrix.shape)
            jump = (matrix + matrix.conj().T) / 2
            jump /= np.linalg.norm(jump, ord=2)
            square = jump @ jump
            generator = (np.kron(jump.T, jump)
                         - (np.kron(square.T, data_identity)
                            + np.kron(data_identity, square)) / 2)
            channel = expm(duration * generator) @ channel
            speed_budget += duration * np.linalg.norm(generator, ord=2)
            trace_budget -= duration * np.trace(generator).real
        log_det_loss = -np.linalg.slogdet(channel)[1]
        movement = np.linalg.norm(channel - np.eye(dimension**2), ord=2)
        eta = np.linalg.norm(channel - unitary_channel, ord=2)
        displacement = np.linalg.norm(unitary_channel - np.eye(dimension**2), ord=2)
        error_floor = displacement**2 / (4 * dimension**2 * (1 + 2 * dimension**2)**2)
        choi_infidelity = 1 - np.trace(unitary_channel.conj().T @ channel).real / dimension**2
        assert movement <= speed_budget <= log_det_loss + 1e-12
        assert eta >= displacement / (1 + 2 * dimension**2)
        assert choi_infidelity >= error_floor
        observations.append({
            "data_dimension": dimension,
            "determinant_identity_residual": abs(log_det_loss - trace_budget),
            "movement": movement,
            "generator_speed_budget": speed_budget,
            "log_determinant_loss": log_det_loss,
            "data_choi_infidelity": choi_infidelity,
            "analytic_choi_infidelity_floor": error_floor,
        })
        assert observations[-1]["determinant_identity_residual"] < 1e-12
    return observations


def run_checks():
    rng = np.random.default_rng(20261130)
    factor_residuals = []
    for dimension in (2, 3, 4, 5, 11, 16):
        for _ in range(30):
            _, residual = gate_factors(rng.uniform(-np.pi, np.pi, dimension), np.eye(dimension))
            factor_residuals.append(residual)
    stage_results = []
    for dimension in (2, 3):
        kernel = rng.normal(size=(dimension, dimension)) + 1j * rng.normal(size=(dimension, dimension))
        basis = np.linalg.qr(kernel)[0]
        phases = rng.uniform(-np.pi, np.pi, dimension)
        for duration in (32.0, 64.0, 128.0):
            stage_results.append(check_schedule(phases, basis, [0.5, 0.5], [(0, 1)], duration))
    phases = np.array([-0.37, 0.37])
    basis = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    triangle = [(0, 1), (1, 2), (2, 0)]
    stage_results.append(check_schedule(phases, basis, [1/3] * 3, triangle, 32, square_root=True))
    stage_results.append(
        check_schedule(phases, basis, [0.2, 0.2, 0.2, 0.4], triangle, 32, square_root=True)
    )
    # A generic splitting of the formerly degenerate pair leaves only singleton blocks.
    stage_results.append(check_schedule(phases, basis, [0.50000001, 0.49999999], [], 32))
    return {
        "algebraic_factor_checks": len(factor_residuals),
        "largest_factorization_residual": max(factor_residuals),
        "reference_entangled_schedules": stage_results,
        "singleton_determinant_checks": singleton_checks(rng),
    }


if __name__ == "__main__":
    print(json.dumps(run_checks(), indent=2))
