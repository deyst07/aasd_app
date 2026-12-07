from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy import select
from sqlalchemy.orm import Session

from algorithms.binary_search import minimum_price
from auth import require_user
from database.database import get_db
from models.models import GoogleApp
from models.users import Users
from render import templates

router = APIRouter()


@router.get("/analysis", response_class=HTMLResponse)
def analysis_page(
    request: Request,
    required_count: int = 50,
    min_installs: int = 100000,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    required_count = max(1, min(required_count, 100000))
    min_installs = max(0, min_installs)

    prices = db.scalars(
        select(GoogleApp.price)
        .where(
            GoogleApp.price > 0,
            GoogleApp.maximum_installs >= min_installs,
        )
        .order_by(GoogleApp.price)
    ).all()
    min_price = minimum_price(prices, required_count)

    return templates.TemplateResponse(
        request=request,
        name="analysis.html",
        context={
            "user": user, "min_price": min_price,
            "required_count": required_count, "min_installs": min_installs,
            "total_analyzed": len(prices),
        },
    )
