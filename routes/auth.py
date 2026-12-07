from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session

from auth import (
    USERNAME_PATTERN,
    check_credentials,
    get_current_user,
    login_user,
    logout_user,
    register_user,
)
from database.database import get_db
from render import templates

router = APIRouter()


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request, db: Session = Depends(get_db)):
    if get_current_user(db, request):
        return RedirectResponse("/home", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"error": None, "username": ""}
    )


@router.post("/login", response_class=HTMLResponse)
def login(
    request: Request,
    db: Session = Depends(get_db),
    username: str = Form(),
    password: str = Form()
):
    user = check_credentials(db, username.strip(), password)
    if user is None:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "error": "Неверное имя пользователя или пароль",
                "username": username
            },
            status_code=401,
        )
    response = RedirectResponse("/home", status_code=303)
    login_user(db, response, user)
    return response


@router.get("/register", response_class=HTMLResponse)
def register_page(request: Request, db: Session = Depends(get_db)):
    if get_current_user(db, request):
        return RedirectResponse("/home", status_code=303)
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"error": None, "username": ""}
    )


@router.post("/register", response_class=HTMLResponse)
def register(
    request: Request,
    db: Session = Depends(get_db),
    username: str = Form(),
    password: str = Form(),
    password_repeat: str = Form()):
    username = username.strip()
    error = None
    if not USERNAME_PATTERN.fullmatch(username):
        error = "Имя от 3 до 30 символов: буквы, цифры, точка, дефис и подчёркивание"
    elif len(password) < 6:
        error = "Пароль должен быть не короче 6 символов"
    elif password != password_repeat:
        error = "Пароли не совпадают"

    user = register_user(db, username, password) if error is None else None
    if error is None and user is None:
        error = "Это имя уже занято"
    if error:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"error": error, "username": username},
            status_code=400,
        )

    response = RedirectResponse("/home", status_code=303)
    login_user(db, response, user)
    return response


@router.post("/logout")
def logout(request: Request, db: Session = Depends(get_db)):
    response = RedirectResponse("/login", status_code=303)
    logout_user(db, response, request)
    return response
