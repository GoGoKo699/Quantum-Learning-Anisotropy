"""Finite algebra checks for sparse gate changes and polarity calibration."""

from itertools import combinations, product

import numpy as np


def gate_entries(quaternion, phases):
    """Nonzero entries of a U(1) × U(2) × U(1) block."""
    a, b, c, d = quaternion
    phase_zero, phase_one, phase_two = phases
    return np.array(
        [
            phase_zero,
            phase_one * (a + 1j * b),
            phase_one * (c + 1j * d),
            phase_one * (-c + 1j * d),
            phase_one * (a - 1j * b),
            phase_two,
        ]
    )


def gate_features(quaternion, phases):
    entries = gate_entries(quaternion, phases)
    return np.outer(entries, entries.conj()).ravel()


def check_gate_kernel():
    """Integrate products of gate features by exact phase and sphere quadrature."""
    axes = np.eye(4)
    signs = np.asarray(list(product((-0.5, 0.5), repeat=4)))
    quaternions = np.vstack((axes, -axes, signs))
    assert np.allclose(np.mean(quaternions**2, axis=0), 1 / 4)
    assert np.allclose(np.mean(quaternions**4, axis=0), 1 / 8)
    mixed_moments = (quaternions**2).T @ (quaternions**2) / len(quaternions)
    assert np.allclose(mixed_moments, (np.ones((4, 4)) + 2 * np.eye(4)) / 24)

    roots = np.exp(2j * np.pi * np.arange(3) / 3)
    features = np.array(
        [
            gate_features(quaternion, phases)
            for quaternion in quaternions
            for phases in product(roots, repeat=3)
        ]
    )
    gram = features.conj().T @ features / len(features)
    rank = np.linalg.matrix_rank(gram, tol=1e-10)
    assert rank == 28
    pseudoinverse = np.linalg.pinv(gram, rcond=1e-10, hermitian=True)

    rng = np.random.default_rng(20261204)
    previous_diagonal = None
    for _ in range(24):
        quaternion = rng.normal(size=4)
        quaternion /= np.linalg.norm(quaternion)
        phases = np.exp(2j * np.pi * rng.random(3))
        feature = gate_features(quaternion, phases)
        diagonal = feature @ pseudoinverse @ feature.conj()
        assert np.allclose(diagonal, rank, atol=1e-10, rtol=0)
        if previous_diagonal is not None:
            assert np.allclose(diagonal * previous_diagonal, rank**2, atol=1e-9, rtol=0)
        previous_diagonal = diagonal

        # A transition probability is an instance of the nonnegative bound.
        bra = rng.normal(size=6) + 1j * rng.normal(size=6)
        bra /= 2 * np.linalg.norm(bra)
        probability = abs(gate_entries(quaternion, phases) @ bra) ** 2
        averaged = np.mean(
            [
                abs(gate_entries(point, phase_choice) @ bra) ** 2
                for point in quaternions
                for phase_choice in product(roots, repeat=3)
            ]
        )
        assert probability <= 36 * averaged + 1e-10
    return {"dimension": int(rank), "quadrature_points": len(features), "samples": 24}


def wall_data(n):
    sites = np.arange(n)
    weights = np.sin(2 * np.pi * (sites - n / 4 - 0.5) / n)
    wall = np.sign(weights).astype(int)
    return weights, wall


def partial_cross_operator(alpha, beta, n, subset):
    complement = tuple(site for site in range(n) if site not in subset)
    order = subset + complement
    keep = 2 ** len(subset)
    left = alpha.reshape((2,) * n).transpose(order).reshape(keep, -1)
    right = beta.reshape((2,) * n).transpose(order).reshape(keep, -1)
    return left @ right.conj().T


def check_common_tails():
    """Compare exact subsystem trace norms to their shared full-system tails."""
    n, max_sites = 12, 2
    weights, wall = wall_data(n)
    bits = (np.arange(2**n)[:, None] >> np.arange(n - 1, -1, -1)) & 1
    statistic = (1 - 2 * bits) @ weights
    wall_index = int(((1 - wall) // 2) @ (1 << np.arange(n - 1, -1, -1)))
    opposite = (2**n - 1) ^ wall_index
    checked = 0
    for probability in (0.0001, 0.017, 0.21):
        c, s = np.sqrt(1 - probability), np.sqrt(probability)
        alpha, beta = np.zeros(2**n), np.zeros(2**n)
        alpha[wall_index], alpha[opposite] = c, s
        beta[wall_index], beta[opposite] = s, -c
        assert abs(alpha @ beta) < 1e-14
        positive_tail = np.sum(alpha[statistic <= max_sites] ** 2)
        negative_tail = np.sum(beta[statistic >= -max_sites] ** 2)
        tails = positive_tail + negative_tail
        assert np.isclose(tails, 2 * probability)
        for size in range(1, max_sites + 1):
            for subset in combinations(range(n), size):
                cross = partial_cross_operator(alpha, beta, n, subset)
                exact = np.linalg.svd(cross, compute_uv=False).sum()
                assert np.isclose(exact, 2 * c * s)
                assert exact <= np.sqrt(2 * tails) + 1e-12
                for angle in (0, np.pi / 4, np.pi / 2):
                    difference = (
                        np.exp(-1j * angle) * cross
                        + np.exp(1j * angle) * cross.conj().T
                    )
                    distance = np.linalg.svd(difference, compute_uv=False).sum() / 2
                    assert distance <= exact + 1e-12
                    checked += 1
    return {"qubits": n, "maximum_retained_sites": max_sites, "cases": checked}


def check_density_margin():
    """Check the signed Fourier coefficient and charged density readout."""
    margins = []
    for n in (32, 64, 128):
        _, wall = wall_data(n)
        frequencies = np.arange(n)
        angles = np.pi * frequencies / n
        assert np.isclose(wall @ np.cos(2 * angles), -2 / np.tan(np.pi / n))
        eta = 1 - 2 * ((n // 16) / (n // 2 - 1))
        correction = np.zeros(n)
        control_sites = np.array([0, n // 2])
        correction[control_sites] = (1 - eta) * wall[control_sites]
        profile = eta * wall + correction
        eigenvalues = np.cos(angles) ** 2
        for alpha in (0.12, 0.2, 0.4):
            depth = int(alpha * n**2)
            powers = eigenvalues**depth
            Fourier_readout = np.fft.ifft(np.fft.fft(profile) * powers).real[0]
            direct = profile.copy()
            for _ in range(depth):
                direct = direct / 2 + (np.roll(direct, -1) + np.roll(direct, 1)) / 4
            assert np.isclose(direct[0], Fourier_readout, atol=1e-12, rtol=0)
            assert Fourier_readout < 0
            margins.append(float(-Fourier_readout))
            wall_readout = np.fft.ifft(np.fft.fft(eta * wall) * powers).real[0]
            leading = -4 * eta * powers[1] / (n * np.tan(np.pi / n))
            assert abs(wall_readout - leading) < eta * powers[1] / 4
            max_kernel_weight = np.max(np.abs(np.fft.ifft(powers)))
            assert abs(Fourier_readout - wall_readout) <= 2 * max_kernel_weight
    return {"cases": len(margins), "minimum_signed_margin": min(margins)}


def check_adaptive_distance():
    """Check the two-shot hybrid bound with a record-dependent second setting."""
    contrast = 0.033
    probabilities = {}
    for polarity in (-1, 1):
        first_success = 0.49 + polarity * contrast / 2
        for first in (0, 1):
            first_weight = first_success if first else 1 - first_success
            second_success = (0.8 if first else 0.1) + polarity * contrast / 2
            probabilities[(polarity, first, 0)] = first_weight * (1 - second_success)
            probabilities[(polarity, first, 1)] = first_weight * second_success
        assert np.isclose(sum(p for (b, _, _), p in probabilities.items() if b == polarity), 1)
    distance = 0.5 * sum(
        abs(probabilities[(1, a, b)] - probabilities[(-1, a, b)])
        for a, b in product((0, 1), repeat=2)
    )
    assert 0 < distance <= 2 * contrast
    return {"transcript_distance": distance, "two_shot_bound": 2 * contrast}


def check_sparse_edits():
    return {
        "gate_kernel": check_gate_kernel(),
        "shared_charge_tails": check_common_tails(),
        "density_readout": check_density_margin(),
        "adaptive_transcript": check_adaptive_distance(),
    }


def main():
    for name, result in check_sparse_edits().items():
        print(f"PASS {name}: {result}")


if __name__ == "__main__":
    main()
