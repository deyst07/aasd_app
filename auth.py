import re
import secrets

from fastapi import Depends, Request
from fastapi.responses import Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from database.database import get_db
from models.sessions import Sessions
from models.users import Users
from security import hash_password, verify_password

COOKIE_NAME = "session_id"
COOKIE_MAX_AGE = 60 * 60 * 24 * 7
USERNAME_PATTERN = re.compile(r"[\w.-]{3,30}")


class NotAuthenticated(Exception):
    pass


def find_user(db: Session, username: str):
    return db.scalar(select(Users).where(Users.username_key == username.lower()))


def register_user(db: Session, username: str, password: str):
    if find_user(db, username):
        return None
    user = Users(username=username, username_key=username.lower(), password=hash_password(password))
    db.add(user)
    try:
        db.commit()
        db.refresh(user)
        return user
    except IntegrityError:
        db.rollback()
        return None


def check_credentials(db: Session, username: str, password: str):
    user = find_user(db, username)
    if user is None or not verify_password(password, user.password):
        return None
    return user


def login_user(db: Session, response: Response, user: Users):
    session_id = secrets.token_urlsafe(32)
    db.add(Sessions(session_id=session_id, user_id=user.id))
    db.commit()
    response.set_cookie(COOKIE_NAME, session_id, max_age=COOKIE_MAX_AGE, httponly=True, samesite="lax")


def get_current_user(db: Session, request: Request):
    session_id = request.cookies.get(COOKIE_NAME)
    if not session_id:
        return None
    return db.scalar(
        select(Users)
        .join(Sessions, Sessions.user_id == Users.id)
        .where(Sessions.session_id == session_id)
    )


def logout_user(db: Session, response: Response, request: Request):
    session_id = request.cookies.get(COOKIE_NAME)
    if session_id:
        session = db.scalar(select(Sessions).where(Sessions.session_id == session_id))
        if session:
            db.delete(session)
            db.commit()
    response.delete_cookie(COOKIE_NAME)


def require_user(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(db, request)
    if user is None:
        raise NotAuthenticated()
    return user
