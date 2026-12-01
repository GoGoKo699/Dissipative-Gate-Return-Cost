# Approximately returned qubit controllers

An exact marginal return condition blocks accurate gates when the supplied controller qubit has a split spectrum. A nonzero return tolerance changes that picture. In the same predetermined, unmonitored Hermitian-jump model with zero Hamiltonian, the accuracy of the gate and the accuracy of returning the controller can be specified separately.

## Model and sharp action law

Fix a data dimension $`d\ge2`$ and a target unitary channel $`\mathcal U(\rho)=U\rho U^\dagger`$ distinct from the identity. The supplied controller state is $`\beta=(I+\Delta Z)/2`$ in its known eigenbasis, with gap $`0\le\Delta\le1`$. The allowed evolution and action $`A=\int_0^T\alpha(t)dt`$ are [as before](mixed-controllers.md#model-action-and-error), with $`\alpha(t)=\tfrac12\|\mathcal L_t\|_{2\to2}`$. Set

```math
\mathcal E(\rho)=\operatorname{Tr}_C\Phi_T(\rho\otimes\beta),\qquad
\epsilon=\tfrac12\|\mathcal E-\mathcal U\|_\diamond,\qquad
r_{\mathrm{mix}}=\tfrac12\left\|
\operatorname{Tr}_S\Phi_T(I_S/d\otimes\beta)-\beta
\right\|_1.
```

**Theorem.** There is an $`\epsilon_*(d,U)\gt0`$ such that, for every fixed $`0\lt\epsilon_0\le\epsilon_*`$ and every tolerance $`r\gt0`$, the minimum action for $`\epsilon\le\epsilon_0`$ and $`r_{\mathrm{mix}}\le r`$ obeys

```math
A_{\min}(\epsilon_0,r;\Delta)
=\Theta_{d,U,\epsilon_0}\!\left(\max\{1,\Delta/r\}\right),
\qquad 0\le\Delta\le1.
```

The constants are uniform over $`\Delta`$ and $`r`$. The same law holds if the construction must return the marginal within $`r`$ on every data input: the stronger requirement already holds for the upper bound. In fact, that construction achieves complete data error at most $`144/A`$ and controller error at most $`144\Delta/A`$ for $`A\ge192`$. When $`r=0`$ with $`\Delta\gt0`$, the earlier [exact return argument](mixed-controller-spectrum.md#why-simple-eigenvalues-obstruct-a-gate) excludes this small gate error even if exact return is imposed only on $`I_S/d`$. The $`\Delta=0`$ construction achieves exact return.

## 1. Marginal tolerance bounds purity loss

Write $`N=2d`$ for the joint dimension and set $`\tau=I_S/d\otimes\beta`$, $`\omega_t=\Phi_t(\tau)`$, and $`F=\operatorname{Tr}(\tau^2)-\operatorname{Tr}(\omega_T^2)`$. For $`E=\omega_T-\tau`$, put $`E_C=\operatorname{Tr}_S E`$. The identity part of $`\beta`$ vanishes in the cross term because $`E_C`$ is traceless. Hence

```math
0\le F=-2\operatorname{Tr}(\tau E)-\|E\|_2^2
=-\frac{\Delta}{d}\operatorname{Tr}(Z E_C)-\|E\|_2^2
\le\frac{2\Delta r_{\mathrm{mix}}}{d}.
```

The factor $`\Delta`$ is important: near the maximally mixed controller, a given marginal error permits proportionally less purity loss.

For $`K_t=-\mathcal L_t\succeq0`$ on Hilbert–Schmidt space, define $`f_t=-\tfrac d{dt}\operatorname{Tr}(\omega_t^2)=\sum_j\|[L_j(t),\omega_t]\|_2^2`$. As $`K_t^2\preceq\|K_t\|_{2\to2}K_t`$, it follows that $`\|\dot\omega_t\|_2^2\le\alpha(t) f_t`$. In particular the entire path has length at most

```math
\int_0^T\|\dot\omega_t\|_2\,dt\le\sqrt{AF}.
```

## 2. Comparing with data-only dissipators

Suppose $`\Delta\gt0`$ and write $`g=\Delta/d`$ for the initial gap between the two $`d`$-dimensional eigenspaces of $`\tau`$. Let $`q=\sqrt{AF}/g`$. If $`q\lt1/4`$, Weyl's bound and the path length keep the two spectral clusters of $`\omega_t`$ separated by at least $`g/2`$. Let $`P_t`$ project onto the upper cluster. The projector itself is absolutely continuous, even if eigenvalues within a cluster cross. Differentiating $`[\omega_t,P_t]=0`$ and $`P_t^2=P_t`$ gives

```math
[\omega_t,\dot P_t]=-[\dot\omega_t,P_t],
\qquad
\|\dot P_t\|_2\le\frac{2}{g}\|\dot\omega_t\|_2.
```

For the inequality, the derivative of a projector is off-diagonal across its two blocks. In an eigenbasis of $`\omega_t`$ the commutator on the left multiplies those entries by eigenvalue differences of magnitude at least $`g/2`$. The off-diagonal part on the right has Hilbert–Schmidt norm at most $`\|\dot\omega_t\|_2`$.

Use the parallel transport $`\dot W_t=[\dot P_t,P_t]W_t`$, $`W_0=I`$. Its generator is anti-Hermitian and $`W_t P_0 W_t^\dagger=P_t`$. In particular $`\|W_T-I\|_\infty\le2q`$. This is a mathematical change of frame. The physical evolution still uses zero Hamiltonian.

First center each Hermitian jump by subtracting its scalar trace part. This leaves the generator and every commutator unchanged. In a Hilbert–Schmidt operator basis, the trace of the double-commutator generator gives

```math
\sum_j\|L_j\|_\infty^2\le\sum_j\operatorname{Tr}(L_j^2)
=\frac{\operatorname{Tr}_{\mathrm{HS}} K_t}{N}
\le2N\alpha(t).
```

Here the trace identity follows by expanding each $`[L_j,[L_j,\cdot]]/2`$: its superoperator trace is $`N\operatorname{Tr}(L_j^2)-(\operatorname{Tr}L_j)^2`$. In the transported frame write $`\widetilde L_j=W_t^\dagger L_j W_t=D_j+O_j`$, with $`D_j`$ block diagonal relative to $`P_0`$ and $`O_j`$ off-diagonal. The spectral-gap argument applied to the off-diagonal entries of the jumps gives

```math
\sum_j\|O_j\|_\infty^2\le\sum_j\|O_j\|_2^2
\le \frac{4}{g^2}f_t.
```

Compare the transported evolution with the generator containing only the $`D_j`$ jumps and no frame Hamiltonian. For a single jump the diamond difference of the dissipators is at most $`4\|\widetilde L_j\|_\infty\|O_j\|_\infty`$. This follows by writing the difference of the two squared commutator maps as a sum of two products, using $`\|[L,\cdot]\|_\diamond\le2\|L\|_\infty`$ and $`\|D_j\|_\infty\le\|\widetilde L_j\|_\infty`$ by pinching. Summing and integrating gives a joint diamond error at most $`8\sqrt{2N}\,q`$ from deleting the off-diagonal jumps. Removing the frame Hamiltonian costs at most $`2\int_0^T\|\dot P_t\|_2dt\le4q`$ in diamond norm. These integrated estimates imply channel bounds by the Duhamel formula because both evolutions have completely positive trace-preserving propagators. Conjugating the final state back costs at most another $`2\|W_T-I\|_\infty\le4q`$.

The comparison begins in the original frame and uses only the fixed controller blocks. Starting it from $`\rho\otimes\beta`$ and tracing out the controller gives a probability mixture $`\mathcal B`$ of two data-only Hermitian-jump evolutions with zero Hamiltonian. Initialization and partial trace cannot increase the channel distance, so

```math
\tfrac12\|\mathcal E-\mathcal B\|_\diamond
\le C_N q,\qquad C_N=4\sqrt{2N}+4.
```

Each data-only evolution has [Choi infidelity at least](mixed-controller-spectrum.md#the-data-channel-floor-is-linear-in-the-singleton-weight) $`c_U\gt0`$ from the target. The same test has failure probability at least $`c_U`$ on their mixture. If $`\epsilon\le c_U/2`$, the triangle inequality therefore forces $`C_Nq\ge c_U/2`$ in the small-$`q`$ case. Including the case $`q\ge1/4`$ gives $`q\ge q_*:=\min\{1/4,c_U/(2C_N)\}`$. Section 1 then implies

```math
A r_{\mathrm{mix}}\ge\frac{q_*^2}{2d}\,\Delta.
```

There is also a constant action lower bound for any spectrum. Integrating the diamond speed of the physical generator and using the centered-jump bound above gives $`\tfrac12\|\mathcal E-\mathrm{id}\|_\diamond\le\int_0^T\sum_j\|L_j\|_\infty^2dt\le2NA`$. Thus $`A\ge(s(U)-\epsilon)/(2N)`$, where $`s(U)=\tfrac12\|\mathcal U-\mathrm{id}\|_\diamond`$. Taking $`\epsilon_*\le\min\{s(U)/2,c_U/2\}`$ proves both lower bounds.

## 3. An unequal-population controller attains the law

Apply the existing [six-stage calibrated schedule](mixed-controller-spectrum.md#an-arbitrary-gate-on-a-maximally-mixed-pair) in the controller's eigenbasis. Each stage, of action $`a=A/6\ge32`$, has two branches on a controller-diagonal input: reverse the label and apply the associated data unitary with probability $`1-p`$, or keep the label with probability $`p\le4/a`$. The branch probabilities are independent of the label and data, including an arbitrary inert reference.

Every all-reversal branch applies $`U`$ and returns the starting label. The probability of any failed reversal is at most $`6p`$, so the complete data-channel error, and even the complete joint error relative to $`\mathcal U(\cdot)\otimes\beta`$, are at most $`6p`$. The controller marginal alone has an exact expression. A net label switch occurs precisely when an odd number of stages failed. The probability of this event is

```math
q_{\mathrm{odd}}=\frac{1-(1-2p)^6}{2},
\qquad
\beta_{\mathrm{out}}=(1-q_{\mathrm{odd}})\beta+q_{\mathrm{odd}}X\beta X,
\qquad
\tfrac12\|\beta_{\mathrm{out}}-\beta\|_1=q_{\mathrm{odd}}\Delta.
```

The trace-distance identity holds for every data input. Together with $`q_{\mathrm{odd}}\le6p\le144/A`$, it gives the advertised upper bounds. An action of at least the maximum of $`192`$, $`144/\epsilon_0`$, and $`144\Delta/r`$ suffices. This bound meets the lower law in $`r`$ and $`\Delta`$ at fixed gate accuracy.

## Scope and checks

The theorem includes a pure controller qubit at $`\Delta=1`$ with marginal tolerance, and a maximally mixed one at $`\Delta=0`$. It gives an action scaling at fixed sufficiently small gate error. The optimal two-error tradeoff when both errors vanish independently, and the corresponding law for arbitrary controller dimensions, remain open. The construction uses calibrated jump couplings. The budget charges their generator action, while [sensitivity to the prescribed angle](mixed-controller-spectrum.md#sensitivity-to-the-prescribed-angle) quantifies the effect of over- or under-rotation. The returned marginal does not certify the return of a supplied purification.

The [verification guide](../verification/README.md) explains the noncommuting path checks and the independent laboratory evolution for unequal populations. The [primary-source comparison](../references/RELATED_WORK.md#mixed-catalytic-controllers) identifies the inherited spectral and parallel-transport tools.
