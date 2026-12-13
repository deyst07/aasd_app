from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from algorithms.louvain import analyze_app_communities
from auth import require_user
from database.database import get_db
from models.models import GoogleApp
from models.users import Users
from render import templates

router = APIRouter()
APPS_PER_CATEGORY = 30
MAX_APPS = 1500


@router.get("/communities", response_class=HTMLResponse)
def communities_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    ranked_apps = (
        select(
            GoogleApp.app_id.label("app_id"),
            GoogleApp.app_name.label("app_name"),
            GoogleApp.category.label("category"),
            GoogleApp.developer_id.label("developer_id"),
            func.row_number().over(
                partition_by=GoogleApp.category,
                order_by=GoogleApp.app_id,
            ).label("category_row"),
        )
        .where(GoogleApp.category.is_not(None))
        .subquery()
    )

    rows = db.execute(
        select(
            ranked_apps.c.app_id,
            ranked_apps.c.app_name,
            ranked_apps.c.category,
            ranked_apps.c.developer_id,
        )
        .where(ranked_apps.c.category_row <= APPS_PER_CATEGORY)
        .order_by(ranked_apps.c.category, ranked_apps.c.app_id)
        .limit(MAX_APPS)
    ).all()

    result = analyze_app_communities(rows)
    return templates.TemplateResponse(
        request=request,
        name="communities.html",
        context={"user": user, **result},
    )
