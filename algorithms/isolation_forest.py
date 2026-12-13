import numpy as np
from sklearn.ensemble import IsolationForest

FEATURES = ("rating", "rating_count", "maximum_installs")


def analyze_app_rows(rows):
    clean_rows = []
    total_rows = 0

    for row in rows:
        total_rows += 1
        try:
            features = [
                float(row.rating),
                float(row.rating_count),
                float(row.maximum_installs),
            ]
        except (TypeError, ValueError):
            continue

        if not np.all(np.isfinite(features)):
            continue

        clean_rows.append((row.app_id, row.app_name, *features))

    if len(clean_rows) < 2:
        return {
            "error": "Недостаточно записей с заполненными числовыми признаками.",
            "total_rows": total_rows,
            "analyzed_rows": len(clean_rows),
            "anomaly_count": 0,
            "top_apps": [],
        }

    X = np.asarray([row[2:] for row in clean_rows], dtype=float)

    model = IsolationForest(
        n_estimators=100,
        max_samples=256,
        contamination=0.01,
        random_state=42,
        n_jobs=-1,
    )
    model.fit(X)

    anomaly_scores = -model.score_samples(X)
    predictions = model.predict(X)
    anomaly_indices = np.flatnonzero(predictions == -1)
    anomaly_indices = sorted(
        anomaly_indices,
        key=lambda index: anomaly_scores[index],
        reverse=True,
    )

    top_apps = []
    for index in anomaly_indices[:10]:
        app_id, app_name, rating, rating_count, installs = clean_rows[int(index)]
        top_apps.append({
            "app_id": app_id,
            "app_name": app_name,
            "rating": rating,
            "rating_count": rating_count,
            "maximum_installs": int(installs),
            "anomaly_score": float(anomaly_scores[index]),
        })

    return {
        "total_rows": total_rows,
        "analyzed_rows": len(clean_rows),
        "anomaly_count": int(len(anomaly_indices)),
        "top_apps": top_apps,
    }
