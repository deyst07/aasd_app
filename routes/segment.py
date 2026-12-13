import time

from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from algorithms.segment_tree import SegmentTree
from auth import require_user
from database.database import get_db
from models.models import GoogleApp
from models.users import Users
from render import templates

router = APIRouter()
_tree_data = None


def get_trees(db):
    global _tree_data
    if _tree_data is None:
        rows = db.execute(
            select(GoogleApp.maximum_installs, GoogleApp.price)
            .order_by(GoogleApp.app_name, GoogleApp.app_id)
        ).all()
        installs = [int(row[0] or 0) for row in rows]
        paid = [1 if (row[1] or 0) > 0 else 0 for row in rows]
        _tree_data = {
            "installs": SegmentTree(installs),
            "paid": SegmentTree(paid),
            "total": len(rows),
            "installs_values": installs,
        }
    return _tree_data


@router.get("/segment", response_class=HTMLResponse)
def segment_page(
    request: Request,
    start: int = 1,
    end: int = 1000,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    trees = get_trees(db)
    total = trees["total"]
    context = {"user": user, "start": start, "end": end, "total": total,
               "result": None, "error": None}

    if start < 1 or end > total or start > end:
        context["error"] = f"Нужно: 1 <= начало <= конец <= {total}."
    else:
        left, right = start - 1, end - 1
        started = time.perf_counter()
        installs_sum = trees["installs"].query(left, right)
        paid_count = trees["paid"].query(left, right)
        tree_ms = (time.perf_counter() - started) * 1000

        started = time.perf_counter()
        brute_sum = sum(trees["installs_values"][left:right + 1])
        brute_ms = (time.perf_counter() - started) * 1000
        context["result"] = {
            "installs_sum": installs_sum, "paid_count": paid_count,
            "count": end - start + 1, "tree_ms": round(tree_ms, 3),
            "brute_ms": round(brute_ms, 3), "brute_sum": brute_sum,
        }

    return templates.TemplateResponse(
        request=request,
        name="segment.html",
        context=context
    )
