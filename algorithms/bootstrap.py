import numpy as np


def bootstrap_summary(values, statistic=np.mean, repeats=300, seed=42, bins=30):
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if not len(values):
        
        raise ValueError("Нет данных для Bootstrap")

    rng = np.random.default_rng(seed)
    estimates = [
        statistic(rng.choice(values, size=len(values), replace=True))
        for _ in range(repeats)
    ]
    low, high = np.percentile(estimates, [2.5, 97.5])
    counts, edges = np.histogram(estimates, bins=bins)

    return {
        "n": int(len(values)),
        "repeats": repeats,
        "observed": float(statistic(values)),
        "low": float(low),
        "high": float(high),
        "hist_counts": counts.tolist(),
        "hist_edges": edges.tolist(),
    }
