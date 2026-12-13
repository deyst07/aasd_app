from fastapi import Depends, FastAPI, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from auth import NotAuthenticated, require_user
from database.database import get_db
from database.init_db import init_db
from models.models import GoogleApp
from models.users import Users
from render import templates
from routes.analysis import router as analysis_router
from routes.apps import router as apps_router
from routes.auth import router as auth_router
from routes.bootstrap import router as bootstrap_router
from routes.communities import router as communities_router
from routes.outliers import router as outliers_router
from routes.segment import router as segment_router
from routes.similarity import router as similarity_router

app = FastAPI(title="Google Play Apps")

app.include_router(auth_router)
app.include_router(apps_router)
app.include_router(analysis_router)
app.include_router(segment_router)
app.include_router(bootstrap_router)
app.include_router(similarity_router)
app.include_router(outliers_router)
app.include_router(communities_router)

@app.on_event("startup")
def startup():
    init_db()


@app.exception_handler(NotAuthenticated)
def not_authenticated_handler(request: Request, exc: NotAuthenticated):
    return RedirectResponse("/login", status_code=303)


@app.get("/")
def root():
    return RedirectResponse("/home", status_code=303)


@app.get("/home")
def home_page(
    request: Request,
    db: Session = Depends(get_db),
    user: Users = Depends(require_user)
):
    total = db.scalar(select(func.count()).select_from(GoogleApp)) or 0
    return templates.TemplateResponse(
        request=request,
        name="home.html",
        context={"user": user, "total": total}
    )
