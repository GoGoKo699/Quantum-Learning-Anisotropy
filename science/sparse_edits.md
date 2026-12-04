# Sparse gate changes and access to a phase label

The [initialization theorem](model.md#4-full-gradient-separation) compares derivatives of a fixed local loss. Here we allow finite changes to the gates and arbitrary measurements on a chosen set of terminal qubits. At diffusive depth a density label can be calibrated from a constant number of fresh specimens at fixed confidence. The phase-label experiment needs exponentially more specimens when the edit budget and retained fraction of output qubits are small enough.

## Access model

Use the ring, fixed-weight nuisance source, and layer distribution from the [common model](model.md). The logical axis is known. An unknown polarity $`b\in\{-1,+1\}`$ maps the recorded sign $`y`$ to the clean class $`by`$. Each shot supplies one fresh specimen and its balanced recorded sign. The goal is to determine the polarity. Preparation records and nuisance labels are unavailable.

An initialized circuit has $`N=nD/2`$ gate positions. On each shot the controller chooses an inspected initialized circuit, replaces up to $`k`$ existing gates by arbitrary members of $`U(1)\times U(2)\times U(1)`$, and selects a terminal subset $`B`$ with at most $`s`$ sites. The experiment applies the edited circuit to the specimen. The controller's quantum access to that specimen is the reduced terminal state on $`B`$. Replacements keep the original matching skeleton. They may depend on the entire initialized circuit, the recorded sign, and previous classical reports. The controller may store terminal states for collective measurement. Choices of gates and subsets are classical. Every inspected initialization counts against the draw budget.

## Finite edit and readout bound

Write $`c_n=\cos(2\pi/n)`$, $`\beta=2/\pi-1/4`$, and $`\mu=(\beta n-\pi)_+c_n^D`$. For integers $`0\le k\le N`$ and $`0\le s\lt\mu`$, define

```math
\Gamma=\min\left\{2,\;
2\exp\left[-\frac{(\mu-s)^2}{8n}\right]
\sum_{j=0}^{k}\binom{N}{j}36^j
\right\}.
```

**Theorem 1.** For any fixed matching schedule, the mean squared maximum one-shot trace distance between the two transverse polarity hypotheses is at most $`\min\{1,2\Gamma\}`$, averaging over the Haar gates. The maximum covers gate replacements, terminal subsets, and transverse axes. With at most $`R`$ independently sampled backbones and $`T`$ specimens, the trace distance between the final states of an adaptive protocol, including its classical record, is at most

```math
\min\left\{1,\;T\sqrt{2R\Gamma}\right\}.
\qquad\text{(1)}
```

For fixed $`\alpha>0`$ and $`D=\lfloor\alpha n^2\rfloor`$, sufficiently small positive constants $`\rho,c`$ depending on $`\alpha`$ and the branch contrast give $`\Gamma=\exp[-\Omega(n)]`$ for $`s\le\rho n`$ and $`k\le c n/\log n`$. Under fair polarities, excess success over $`1/2`$ is at most half of (1). Polynomially many specimens and inspected draws consequently give exponentially small advantage.

### Common charge tails

Let $`Q_f=\sum_j f_j Z_j`$ be the aligned [first harmonic](coherence_bound.md#3-an-exact-identity-for-matching-projections). At fixed nuisance value and matching schedule, the Haar-averaged means are at least $`\mu`$ for the $`z_x`$ branch and at most $`-\mu`$ for its complement. The [negative-association estimate](coherence_bound.md#4-weighted-concentration-with-explicit-constants) applies at thresholds $`\pm s`$. Indeed $`Q_f=n-4T_f`$ on the half-filled sector, so changing the threshold from zero to $`s`$ leaves a gap of at least $`(\mu-s)/4`$ in the weighted occupation statistic $`T_f`$.

For a circuit $`V`$ write

```math
F_s(V)=\sum_xp_x\left[
\Pr_{V z_x}(Q_f\le s)+\Pr_{V\bar z_x}(Q_f\ge -s)
\right].
```

The probabilities refer to computational-basis measurements of the evolved branches. Averaging the original Haar circuit at fixed matching schedule gives

```math
0\le F_s(V)\le2,\qquad
\mathbb E F_s(U)\le 2\exp\left[-\frac{(\mu-s)^2}{8n}\right].
\qquad\text{(2)}
```

### Removing output qubits from the charge test

Fix a permitted subset $`B`$. Project onto the nonnegative spectrum of $`\sum_{j\notin B}f_j Z_j`$ with $`\Pi`$. Omitting $`B`$ changes the full statistic by at most $`s`$ on any basis string. Thus the errors $`e_{+,x}=\lVert (I-\Pi)V|z_x\rangle\rVert^2`$ and $`e_{-,x}=\lVert \Pi V|\bar z_x\rangle\rVert^2`$ are bounded by the respective tails in the definition of $`F_s`$.

Set $`S_{B,x}=\mathrm{Tr}_{B^c}(V|z_x\rangle\langle\bar z_x|V^\dagger)`$. For any $`O_B`$ of operator norm at most one, split $`\langle V\bar z_x|(O_B\otimes I)|Vz_x\rangle`$ at $`\Pi`$. Since $`\Pi`$ commutes with $`O_B\otimes I`$, Cauchy–Schwarz bounds the absolute value by $`\sqrt{e_{+,x}}+\sqrt{e_{-,x}}`$. Trace-norm duality and weighted Cauchy–Schwarz give

```math
\left\lVert \sum_xp_x S_{B,x}\right\rVert_1
\le\sum_xp_x\lVert S_{B,x}\rVert_1
\le\sqrt{2F_s(V)}.
\qquad\text{(3)}
```

At transverse azimuth $`\theta`$, the reduced-state difference between the two polarity hypotheses at recorded sign $`y`$ is $`y(e^{-i\theta}S_B+e^{i\theta}S_B^\dagger)`$, with $`S_B=\sum_xp_x S_{B,x}`$. Its half trace norm is at most $`\lVert S_B\rVert_1`$. Bound (3) uses the same full-system tails for every permitted subsystem and azimuth.

### Uniformity over continuous gate choices

Fix an edit support $`J`$ of size $`j`$ and freeze all other gates. As a function of the replacements, $`F_s`$ contains one copy of every gate entry and one conjugate copy per gate. There are six potentially nonzero entries for each gate, so the function belongs to a Haar $`L^2`$ space of dimension at most $`36^j`$ that is invariant under left translations.

For any such space of dimension $`d`$, choose an orthonormal basis $`\phi_a`$. The diagonal kernel $`\sum_a|\phi_a(g)|^2`$ is invariant under translations and therefore constant, with integral $`d`$. Cauchy–Schwarz gives $`\lVert F_s\rVert_\infty^2\le d\int F_s^2`$. As $`F_s`$ is nonnegative, $`\int F_s^2\le \lVert F_s\rVert_\infty\int F_s`$, so

```math
\sup_{G_J}F_s \le 36^j\int F_s\,dG_J.
\qquad\text{(4)}
```

The inequality includes the zero function. Average over the frozen gates and bound the maximum over supports by the sum over supports. Equation (2) yields $`\mathbb E\max_{\mathrm{edits}} F_s\le\Gamma`$. The maximum precedes the expectation, which allows choosing the replacements after seeing the initialization.

At diffusive depth, $`\mu/n\longrightarrow\beta e^{-2\pi^2\alpha}`$. For $`s\le\mu/2`$, the tail exponent is a negative constant times $`n`$. The support sum is at most $`(k+1)(36N)^k`$ with $`N=\Theta(n^3)`$. Taking $`c`$ small enough leaves a strictly negative linear exponent. Equations (3) and (4) give the mean-square estimate in Theorem 1. Markov's inequality also gives exponential suppression on all but an exponentially small fraction of the draws.

### Adaptive experiments

Condition on the list of $`R`$ independent initializations. The controller can draw from this list in sequence. The list is independent of the polarity. Let $`F^*`$ be the largest allowed $`F_s`$ across the list. At identical past classical records, the next shot uses the same settings under both hypotheses. Its fresh reduced output has half trace-norm difference at most $`\sqrt{2F^*}`$.

Replace one fresh output at a time in a hybrid of the two protocols. At the replaced step the past state is common, and tensoring the fresh state adds at most that distance in each classical branch. All later processing is contractive, including retention and joint measurement of multiple outputs. The triangle inequality gives $`T\sqrt{2F^*}`$. Average over the list and use Jensen's inequality and $`\mathbb EF^*\le R\Gamma`$ to obtain (1). For purely classical reports the same argument bounds total variation.

## Density calibration with the same circuit ensemble

**Theorem 2.** At fixed $`\alpha>1/\pi^2`$ and depth $`D=\lfloor\alpha n^2\rfloor`$, independently drawn unedited circuits yield a density-polarity test using $`O_\alpha(\log(1/\delta))`$ specimens and the same number of draws, with error at most $`\delta`$. A constant fraction of individual draws also have a positive signed density margin bounded away from zero.

Let $`P`$ be the [one-body lazy walk](density_transport.md#2-the-one-body-transfer-matrix). With $`\eta=1-2p\ge2/3`$, the positive class has mean profile $`\bar q=\eta q^{\mathrm{wall}}+r_{\mathrm{ctrl}}`$. The correction is supported at the two control-rail sites and has $`\ell_1`$ norm at most two. The ensemble-averaged positive-class readout is $`m_D=(P^D\bar q)_0`$. The negative-class mean is its opposite.

The first Fourier pair contributes $`-4\eta\cot(\pi/n)\lambda_1^D/n`$, since $`\sum_j q_j^{\mathrm{wall}}\cos(2\pi j/n)=-2\cot(\pi/n)`$. Here $`\lambda_j=\cos^2(\pi j/n)`$. With $`D\ge n^2/\pi^2`$, the [Fourier decay estimate](density_transport.md#4-a-suffix-fourier-bound-with-explicit-constants) bounds the other nonzero wall modes by $`2\eta\lambda_1^D\sum_{j=2}^{\infty}e^{-(j^2-1)}\lt\eta\lambda_1^D/4`$ in absolute value. The heat kernel satisfies $`\lVert P^D e_0\rVert_\infty=O_\alpha(1/n)`$ from its Fourier expansion and $`\lambda_j^D\le e^{-\pi^2 D j^2/n^2}`$ for $`j\le n/2`$. The two control sites contribute $`O_\alpha(1/n)`$. Since $`\lambda_1^D\longrightarrow e^{-\pi^2\alpha}`$, for large enough $`n`$ there is a constant $`c_\alpha>0`$ with $`m_D\le-c_\alpha`$.

For a specimen with recorded sign $`y`$, measure the original $`Z_0`$ and return $`-yr_{\mathrm{meas}}`$. This bounded statistic has mean $`-b m_D`$. Draw a new circuit each time and use the sign of the sum. Hoeffding gives error at most $`\exp(-T c_\alpha^2/2)`$. By boundedness, an individual draw has signed density margin at least $`c_\alpha/2`$ with probability at least $`c_\alpha/(2-c_\alpha)`$. This concerns the readout margin. The density-gradient lower bound remains an ensemble moment.

## Resources and comparison

Each specimen uses $`nD/2`$ classifier gates and $`O(n^2)`$ preparation gates on $`n`$ qubits. Replacing one existing native block leaves the gate count fixed. At diffusive depth the total is $`\Theta(n^3)`$ native two-qubit gates per specimen. The density procedure keeps only classical signs. The allowed phase experiments can retain up to $`sT`$ output qubits before discards. These guarantees use the original ideal Haar gate model.

[Arrasmith et al.](https://doi.org/10.22331/q-2021-10-05-558) relate gradient concentration to cost differences at fixed parameter displacements or independently sampled initial points. Here the charge partition supplies a reduced-state bound, and the Haar estimate makes it simultaneous for chosen gate positions, full continuous replacement gates, and terminal subsystems. The matched experiment changes only the label axis. The theorem supplies a sufficient protected edit radius. The [exact decoder](data_encoding.md) still gives a successful assignment when the full circuit can be chosen. The largest protected radius remains open.
