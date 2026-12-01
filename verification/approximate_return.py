"""Finite checks of the split-qubit return law."""

import json

import numpy as np
from scipy.integrate import quad

from mixed_spectrum import (
    calibrated_swap,
    direct_stage,
    gate_factors,
    gate_stages,
    trace_distance,
)


def controller_marginal(state, data_dimension):
    return state.reshape(2, data_dimension, 2, data_dimension).trace(axis1=1, axis2=3)


def check_calibrated_schedule(gap, duration, data_dimension):
    """Compare label parity with direct laboratory evolution on a Choi input."""
    phases = np.linspace(-0.8, 0.65, data_dimension)
    basis = np.fft.fft(np.eye(data_dimension)) / np.sqrt(data_dimension)
    (target, *factors), _ = gate_factors(phases, basis)
    angle, failure = calibrated_swap(duration)
    controller = np.diag([(1 + gap) / 2, (1 - gap) / 2])
    bell = np.eye(data_dimension).reshape(-1) / np.sqrt(data_dimension)
    bell_density = np.outer(bell, bell)
    state = np.kron(controller, bell_density).astype(complex)
    for first, second, gate in gate_stages(factors, 0, 1):
        state = direct_stage(state, (first, second), np.kron(gate, np.eye(data_dimension)),
                             angle, duration)

    odd_probability = (1 - (1 - 2 * failure) ** 6) / 2
    expected_controller = (1 - odd_probability) * controller + odd_probability * controller[::-1, ::-1]
    actual_controller = controller_marginal(state, data_dimension**2)
    defect = trace_distance(actual_controller, controller)
    marginal_residual = trace_distance(actual_controller, expected_controller)
    assert marginal_residual < 5e-9
    assert abs(defect - gap * odd_probability) < 5e-9

    output = np.kron(target, np.eye(data_dimension)) @ bell
    target_state = np.kron(controller, np.outer(output, output.conj()))
    joint_error = trace_distance(state, target_state)
    assert joint_error <= 6 * failure + 5e-9
    assert defect <= 144 * gap / (6 * duration) + 5e-9
    return {
        "gap": gap,
        "data_dimension": data_dimension,
        "action": 6 * duration,
        "controller_defect": defect,
        "parity_prediction": gap * odd_probability,
        "controller_marginal_residual": marginal_residual,
        "joint_choi_half_trace_error": joint_error,
        "joint_channel_upper_bound": 6 * failure,
    }


def dissipator_matrix(jumps):
    dimension = len(jumps[0])
    identity = np.eye(dimension)
    generator = np.zeros((dimension**2, dimension**2), dtype=complex)
    for jump in jumps:
        square = jump @ jump
        generator += (np.kron(jump.T, jump)
                      - (np.kron(square.T, identity) + np.kron(identity, square)) / 2)
    return generator


def check_projector(state, derivative, jumps, dimension, initial_gap):
    """Evaluate the cluster bound and projector derivative entry by entry."""
    eigenvalues, basis = np.linalg.eigh(state)
    eigenvectors = basis[:, dimension:]
    projector = eigenvectors @ eigenvectors.conj().T
    cluster_gap = eigenvalues[dimension] - eigenvalues[dimension - 1]
    spacing = eigenvalues[dimension:] - eigenvalues[:dimension, None]
    assert cluster_gap >= initial_gap / 2

    rotated_derivative = basis.conj().T @ derivative @ basis
    lower_upper = rotated_derivative[:dimension, dimension:] / spacing
    derivative_in_basis = np.zeros_like(derivative)
    derivative_in_basis[:dimension, dimension:] = lower_upper
    derivative_in_basis[dimension:, :dimension] = lower_upper.conj().T
    projector_derivative = basis @ derivative_in_basis @ basis.conj().T
    commutator_residual = np.linalg.norm(
        state @ projector_derivative - projector_derivative @ state
        + derivative @ projector - projector @ derivative
    )
    assert commutator_residual < 2e-12
    assert np.linalg.norm(projector_derivative) <= 2 * np.linalg.norm(derivative) / initial_gap + 2e-12

    complement = np.eye(len(state)) - projector
    off_block_norm = sum(
        np.linalg.norm(projector @ jump @ complement + complement @ jump @ projector) ** 2
        for jump in jumps
    )
    commutator_norm = sum(np.linalg.norm(jump @ state - state @ jump) ** 2 for jump in jumps)
    assert off_block_norm <= 4 * commutator_norm / initial_gap**2 + 2e-12
    return float(cluster_gap / initial_gap), float(commutator_residual)


def check_noncommuting_path(rng, dimension, gap):
    """Integrate two Hermitian generators with unrelated eigenbases exactly."""
    joint_dimension = 2 * dimension
    controller = np.diag([(1 + gap) / 2, (1 - gap) / 2])
    origin = np.kron(controller, np.eye(dimension) / dimension)
    state = origin.copy()
    action = 0.0
    length = 0.0
    minimum_relative_gap = 1.0
    maximum_residual = 0.0
    for duration in (0.015, 0.025):
        jumps = []
        for _ in range(2):
            entries = rng.normal(size=state.shape) + 1j * rng.normal(size=state.shape)
            jump = entries + entries.conj().T
            jump -= np.trace(jump) * np.eye(joint_dimension) / joint_dimension
            jumps.append(jump / np.linalg.norm(jump, ord=2))

        generator = dissipator_matrix(jumps)
        rates, modes = np.linalg.eigh(generator)
        trace_sum = sum(np.linalg.norm(jump) ** 2 for jump in jumps)
        strength = -rates[0] / 2
        assert abs(trace_sum + np.trace(generator).real / joint_dimension) < 2e-12
        assert sum(np.linalg.norm(jump, ord=2) ** 2 for jump in jumps) <= 2 * joint_dimension * strength
        initial_coefficients = modes.conj().T @ state.reshape(-1, order="F")

        def point(time):
            coefficients = np.exp(time * rates) * initial_coefficients
            matrix = (modes @ coefficients).reshape(state.shape, order="F")
            velocity = (modes @ (rates * coefficients)).reshape(state.shape, order="F")
            return matrix, velocity

        length += quad(lambda time: np.linalg.norm(point(time)[1]), 0, duration,
                       epsabs=1e-12, epsrel=1e-10)[0]
        action += strength * duration
        for time in np.linspace(0, duration, 7):
            matrix, velocity = point(time)
            relative_gap, residual = check_projector(matrix, velocity, jumps, dimension, gap / dimension)
            minimum_relative_gap = min(minimum_relative_gap, relative_gap)
            maximum_residual = max(maximum_residual, residual)
        state, _ = point(duration)

    purity_loss = np.linalg.norm(origin) ** 2 - np.linalg.norm(state) ** 2
    return_error = trace_distance(controller_marginal(state, dimension), controller)
    assert 0 < purity_loss <= 2 * gap * return_error / dimension + 2e-12
    assert length <= np.sqrt(action * purity_loss) + 2e-12
    assert np.sqrt(action * purity_loss) < gap / (4 * dimension)
    return {
        "gap": gap,
        "data_dimension": dimension,
        "action": float(action),
        "purity_loss": float(purity_loss),
        "purity_loss_upper_bound": 2 * gap * return_error / dimension,
        "path_length": float(length),
        "path_length_upper_bound": float(np.sqrt(action * purity_loss)),
        "minimum_relative_cluster_gap": minimum_relative_gap,
        "maximum_projector_derivative_residual": maximum_residual,
    }


def run_checks():
    rng = np.random.default_rng(20261201)
    return {
        "calibrated_schedules": [
            check_calibrated_schedule(gap, duration, dimension)
            for dimension, duration in ((2, 32), (2, 128), (3, 64))
            for gap in (0, 1e-4, 0.3, 1)
        ],
        "noncommuting_paths": [
            check_noncommuting_path(rng, dimension, gap)
            for dimension in (2, 3)
            for gap in (1e-4, 0.3, 1)
        ],
    }


if __name__ == "__main__":
    print(json.dumps(run_checks(), indent=2))
