from difflib import SequenceMatcher

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from algorithms.max_heap import get_top_apps
from auth import require_user
from database.database import get_db
from models.models import GoogleApp
from models.users import Users
from render import templates

router = APIRouter()
PAGE_LIMIT = 50
SEARCH_LIMIT = 30


def _title_suggestions(db: Session, query: str, limit: int = 5):
    compact = " ".join(query.split())
    tokens = [part for part in compact.split() if len(part) >= 2]
    seeds = list(dict.fromkeys(token[:2] for token in tokens))
    if not seeds:
        seeds = [compact[:2]] if len(compact) >= 2 else []
    if not seeds:
        return []

    candidate_filter = or_(*(GoogleApp.app_name.ilike(f"%{seed}%") for seed in seeds))
    candidates = db.scalars(
        select(GoogleApp)
        .where(candidate_filter)
        .limit(2000)
    ).all()
    query_folded = compact.casefold()
    ranked = []
    seen = set()
    for app in candidates:
        title = app.app_name or ""
        key = title.casefold()
        if key in seen:
            continue
        seen.add(key)
        title_words = [word for word in key.split() if word]
        ratio = max(
            [SequenceMatcher(None, query_folded, key).ratio()]
            + [SequenceMatcher(None, query_folded, word).ratio() for word in title_words]
        )
        if query_folded in key:
            ratio = max(ratio, 0.8)
        if ratio >= 0.30:
            ranked.append((ratio, app))
    ranked.sort(key=lambda item: (item[0], (item[1].app_name or "").casefold()), reverse=True)
    return [app for _, app in ranked[:limit]]


@router.get("/apps", response_class=HTMLResponse)
def apps_page(
    request: Request,
    page: int = 1,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    page = max(page, 1)
    total = db.scalar(select(func.count()).select_from(GoogleApp)) or 0
    top_rows = db.execute(
        select(
            GoogleApp.app_id,
            GoogleApp.app_name,
            GoogleApp.developer_id,
            GoogleApp.maximum_installs,
        ).where(GoogleApp.maximum_installs.is_not(None))
    ).yield_per(1000)
    top_apps = get_top_apps(top_rows, limit=10)

    apps = db.scalars(
        select(GoogleApp)
        .order_by(GoogleApp.app_name, GoogleApp.app_id)
        .offset((page - 1) * PAGE_LIMIT)
        .limit(PAGE_LIMIT)
    ).all()

    return templates.TemplateResponse(
        request=request,
        name="apps.html",
        context={
            "user": user, "apps": apps, "top_apps": top_apps, "page": page,
            "first_number": (page - 1) * PAGE_LIMIT + 1,
            "has_next": page * PAGE_LIMIT < total,
        },
    )


@router.get("/apps/{app_id}", response_class=HTMLResponse)
def app_detail(
    request: Request,
    app_id: str,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    app = db.get(GoogleApp, app_id)
    if app is None:
        return templates.TemplateResponse(
            request=request,
            name="search_result.html",
            context={"user": user, "query": app_id, "apps": [], "suggestions": []},
            status_code=404,
        )
    return templates.TemplateResponse(
        request=request,
        name="app_detail.html",
        context={"user": user, "app": app},
    )


@router.post("/search", response_class=HTMLResponse)
def search_by_name(
    request: Request,
    app_name: str = Form(),
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    query = " ".join(app_name.split())
    if not query:
        return RedirectResponse("/apps", status_code=303)

    apps = db.scalars(
        select(GoogleApp)
        .where(GoogleApp.app_name.ilike(f"%{query}%"))
        .order_by(GoogleApp.app_name, GoogleApp.app_id)
        .limit(SEARCH_LIMIT)
    ).all()
    suggestions = _title_suggestions(db, query) if not apps else []

    return templates.TemplateResponse(
        request=request,
        name="search_result.html",
        context={"user": user, "query": query, "apps": apps, "suggestions": suggestions},
        status_code=200 if apps or suggestions else 404,
    )
