import numpy as np


def lognormal_params_from_ci(mean, lower_95, upper_95):
    """
    Given a mean and 95% CI (lower, upper) for a lognormal variable,
    approximate the underlying normal parameters (mu, sigma).

    We assume:
      lower_95 ≈ exp(mu - 1.96 * sigma)
      upper_95 ≈ exp(mu + 1.96 * sigma)
    """
    if lower_95 <= 0 or upper_95 <= 0:
        raise ValueError("Lower and upper 95% bounds must be > 0 for lognormal.")

    ln_lower = np.log(lower_95)
    ln_upper = np.log(upper_95)

    sigma = (ln_upper - ln_lower) / (2 * 1.96)
    mu = (ln_upper + ln_lower) / 2.0

    return mu, sigma


def simulate_emissions(
    n_applied_kg_per_ha,
    ef_mean_fraction,
    ef_lower_95_fraction,
    ef_upper_95_fraction,
    n_iter=10000,
    random_seed=None,
):
    """
    Simulate N2O emissions (kg N2O-N/ha) using a lognormal EF.
    """
    if random_seed is not None:
        np.random.seed(random_seed)

    mu, sigma = lognormal_params_from_ci(
        ef_mean_fraction, ef_lower_95_fraction, ef_upper_95_fraction
    )

    ef_samples = np.random.lognormal(mean=mu, sigma=sigma, size=n_iter)
    emissions = ef_samples * n_applied_kg_per_ha

    return emissions


def summarise_distribution(samples):
    samples = np.asarray(samples)
    return {
        "mean": float(np.mean(samples)),
        "median": float(np.median(samples)),
        "p5": float(np.percentile(samples, 5)),
        "p95": float(np.percentile(samples, 95)),
    }
