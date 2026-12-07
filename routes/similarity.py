from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from algorithms.minhash_lsh import find_developer_names, find_similar
from auth import require_user
from database.database import get_db
from models.users import Users
from render import templates

router = APIRouter()


@router.get("/similarity", response_class=HTMLResponse)
def similarity_page(
    request: Request,
    developer: str = "",
    db: Session = Depends(get_db),
    user: Users = Depends(require_user),
):
    result = find_similar(db, developer.strip()) if developer.strip() else None
    suggestions = (
        find_developer_names(db, developer)
        if developer.strip() and result is None
        else []
    )

    return templates.TemplateResponse(
        request=request,
        name="similarity.html",
        context={
            "user": user,
            "developer": developer,
            "result": result,
            "suggestions": suggestions,
            "not_found": bool(developer.strip()) and result is None and not suggestions,
        },
    )
