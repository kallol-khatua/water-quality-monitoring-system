import os
import secrets
from datetime import UTC, datetime, timedelta
from uuid import UUID, uuid4

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from .core import database, digest

router = APIRouter(prefix="/api/v1/auth")
hasher = PasswordHasher()
dummy_password = hasher.hash(secrets.token_urlsafe())
bearer = HTTPBearer(auto_error=False)
cookie_path = "/api/v1/auth"


class Credentials(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=256)
    remember: bool = False


class Enrollment(Credentials):
    invitation: str = Field(min_length=16, max_length=256)
    password: str = Field(min_length=12, max_length=256)


def secret():
    value = os.environ.get("JWT_SECRET", "")
    if len(value) < 32:
        raise RuntimeError("Configure JWT_SECRET with at least 32 random characters.")
    return value


def identity(auth: HTTPAuthorizationCredentials | None = Depends(bearer)):
    try:
        claims = jwt.decode(auth.credentials if auth else "", secret(), algorithms=["HS256"],
                            issuer="current", options={"require": ["exp", "sub", "sid"]})
        user = UUID(claims["sub"])
        with database() as cur:
            cur.execute("SELECT 1 FROM sessions WHERE owner=%s AND digest=%s AND expires_at>now()",
                        (user, claims["sid"]))
            if cur.fetchone():
                return user
    except (jwt.InvalidTokenError, ValueError, KeyError):
        pass
    raise HTTPException(401, "Please sign in.")


def issue(cur, account, response, expires, persistent):
    token = secrets.token_urlsafe(48)
    sid = digest(token)
    cur.execute("INSERT INTO sessions VALUES (%s,%s,%s)", (sid, account["id"], expires))
    response.set_cookie("current_refresh", token, httponly=True, samesite="strict",
                        secure=os.getenv("COOKIE_SECURE", "false").lower() == "true",
                        expires=expires if persistent else None, path=cookie_path)
    access = jwt.encode({"sub": str(account["id"]), "sid": sid, "iss": "current",
                         "exp": datetime.now(UTC) + timedelta(minutes=15)}, secret(), algorithm="HS256")
    return {"token": access, "email": account["email"]}


@router.post("/enroll", status_code=201)
def enroll(data: Enrollment):
    email = data.email.strip().lower()
    with database() as cur:
        cur.execute("DELETE FROM invitations WHERE digest=%s AND email=%s AND expires_at>now() RETURNING email",
                    (digest(data.invitation), email))
        if not cur.fetchone():
            raise HTTPException(400, "Invitation invalid or expired.")
        user = uuid4()
        cur.execute("INSERT INTO accounts VALUES (%s,%s,%s) ON CONFLICT(email) DO NOTHING RETURNING id",
                    (user, email, hasher.hash(data.password)))
        if not cur.fetchone():
            raise HTTPException(409, "Account already exists.")
        cur.execute("INSERT INTO monitors(owner) VALUES (%s)", (user,))
    return {"created": True}


@router.post("/login")
def login(data: Credentials, response: Response):
    with database() as cur:
        cur.execute("SELECT * FROM accounts WHERE email=%s", (data.email.strip().lower(),))
        account = cur.fetchone()
        try:
            hasher.verify(account["password_hash"] if account else dummy_password, data.password)
        except VerifyMismatchError:
            raise HTTPException(401, "Email or password is incorrect.")
        if not account:
            raise HTTPException(401, "Email or password is incorrect.")
        return issue(cur, account, response, datetime.now(UTC) + timedelta(days=30 if data.remember else 1),
                     data.remember)


@router.post("/refresh")
def refresh(request: Request, response: Response):
    with database() as cur:
        cur.execute("DELETE FROM sessions WHERE digest=%s AND expires_at>now() RETURNING owner,expires_at",
                    (digest(request.cookies.get("current_refresh", "")),))
        session = cur.fetchone()
        if not session:
            raise HTTPException(401, "Session expired.")
        cur.execute("SELECT id,email FROM accounts WHERE id=%s", (session["owner"],))
        account = cur.fetchone()
        return issue(cur, account, response, session["expires_at"],
                     session["expires_at"] > datetime.now(UTC) + timedelta(days=1))


@router.post("/logout")
def logout(request: Request, response: Response):
    with database() as cur:
        cur.execute("DELETE FROM sessions WHERE digest=%s", (digest(request.cookies.get("current_refresh", "")),))
    response.delete_cookie("current_refresh", path=cookie_path)
    return {"signed_out": True}

