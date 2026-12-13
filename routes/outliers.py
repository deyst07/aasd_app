from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from algorithms.isolation_forest import analyze_app_rows
from auth import require_user
from database.database import get_db
from models.models import GoogleApp
from models.users import Users
from render import templates

router = APIRouter()


@router.get("/outliers", response_class=HTMLResponse)
def outliers_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    rows = db.execute(
        select(
            GoogleApp.app_id,
            GoogleApp.app_name,
            GoogleApp.rating,
            GoogleApp.rating_count,
            GoogleApp.maximum_installs,
        )
    ).all()

    result = analyze_app_rows(rows)

    return templates.TemplateResponse(
        request=request,
        name="outliers.html",
        context={"user": user, **result},
    )
