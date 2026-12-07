import random

import numpy as np
from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from algorithms.bootstrap import bootstrap_summary
from auth import require_user
from database.database import get_db
from models.models import GoogleApp
from models.users import Users
from render import templates

router = APIRouter()


def prepare_bars(summary):
    counts, edges = summary["hist_counts"], summary["hist_edges"]
    top = max(counts) or 1
    bars = []
    for index, count in enumerate(counts):
        left, right = edges[index], edges[index + 1]
        middle = (left + right) / 2
        bars.append({
            "height": round(100 * count / top, 1), "count": count,
            "left": left, "right": right,
            "inside": summary["low"] <= middle <= summary["high"],
        })
    return bars


@router.get("/bootstrap", response_class=HTMLResponse)
def bootstrap_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    values = db.scalars(
        select(GoogleApp.maximum_installs).where(GoogleApp.maximum_installs.is_not(None))
    ).all()
    if len(values) > 10000:
        values = random.Random(42).sample(values, 10000)

    mean_result = bootstrap_summary(values, statistic=np.mean)
    median_result = bootstrap_summary(values, statistic=np.median)

    stats = []
    for key, title in (("mean", "Среднее"), ("median", "Медиана")):
        summary = mean_result if key == "mean" else median_result
        stats.append({"title": title, "summary": summary, "bars": prepare_bars(summary)})

    ratio = None
    if median_result["observed"] > 0:
        ratio = mean_result["observed"] / median_result["observed"]

    return templates.TemplateResponse(
        request=request,
        name="bootstrap.html",
        context={
            "user": user,
            "stats": stats,
            "ratio": ratio,
        },
    )
