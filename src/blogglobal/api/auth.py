import hashlib
import os
import secrets
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from pwdlib import PasswordHash

from .db import connect

router = APIRouter(prefix='/api/sessao')
passwords = PasswordHash.recommended()
DUMMY_HASH = passwords.hash(secrets.token_urlsafe(32))
COOKIE = 'mentormind_blog_session'


def require_origin(request: Request):
    origins = {o.strip() for o in os.getenv('BLOG_ORIGINS', 'http://127.0.0.1:4321').split(',')}
    if request.headers.get('origin') not in origins:
        raise HTTPException(403, 'Origem não permitida.')


def require_user(request: Request):
    token = request.cookies.get(COOKIE, '')
    with connect() as db:
        user = db.execute('SELECT u.id, u.email FROM blog_sessions s JOIN blog_users u ON u.id=s.user_id WHERE s.token_hash=%s AND s.expires_at>now()', (hashlib.sha256(token.encode()).hexdigest(),)).fetchone()
    if not user:
        raise HTTPException(401, 'Entre para gerenciar o blog.')
    return user


class Login(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=256)


@router.get('')
def session(user=Depends(require_user)):
    return {'email': user['email']}


@router.post('', dependencies=[Depends(require_origin)])
def login(body: Login, request: Request, response: Response):
    email = body.email.strip().lower()
    # Limites persistentes por identidade e IP; não confiar em X-Forwarded-For enviado pelo cliente.
    keys = ['ip:' + (request.client.host if request.client else 'unknown'), 'email:' + hashlib.sha256(email.encode()).hexdigest()]
    with connect() as db:
        limited = False
        db.execute("DELETE FROM blog_login_attempts WHERE window_start<now()-interval '1 day'")
        for key in keys:
            row = db.execute('INSERT INTO blog_login_attempts(key,attempts) VALUES(%s,1) ON CONFLICT(key) DO UPDATE SET attempts=CASE WHEN blog_login_attempts.window_start<now()-interval \'15 minutes\' THEN 1 ELSE blog_login_attempts.attempts+1 END, window_start=CASE WHEN blog_login_attempts.window_start<now()-interval \'15 minutes\' THEN now() ELSE blog_login_attempts.window_start END RETURNING attempts', (key,)).fetchone()
            limited = limited or row['attempts'] > 15
            if limited:
                break
        user = db.execute('SELECT * FROM blog_users WHERE email=%s', (email,)).fetchone()
    if limited:
        raise HTTPException(429, 'Muitas tentativas. Aguarde 15 minutos.')
    valid = passwords.verify(body.password, user['password_hash'] if user else DUMMY_HASH)
    if not user or not valid:
        raise HTTPException(401, 'E-mail ou senha incorretos.')
    token = secrets.token_urlsafe(48)
    with connect() as db:
        db.execute('DELETE FROM blog_sessions WHERE expires_at<now()')
        # Rotação da sessão antiga neste navegador.
        old = request.cookies.get(COOKIE, '')
        db.execute('DELETE FROM blog_sessions WHERE token_hash=%s', (hashlib.sha256(old.encode()).hexdigest(),))
        db.execute('INSERT INTO blog_sessions(token_hash,user_id,expires_at) VALUES(%s,%s,%s)', (hashlib.sha256(token.encode()).hexdigest(), user['id'], datetime.now(timezone.utc) + timedelta(hours=8)))
    response.set_cookie(COOKIE, token, max_age=28800, httponly=True, secure=os.getenv('BLOG_SECURE_COOKIES', 'true').lower() == 'true', samesite='strict', path='/api')
    return {'email': email}


@router.delete('', dependencies=[Depends(require_origin)])
def logout(request: Request, response: Response):
    token = request.cookies.get(COOKIE, '')
    with connect() as db:
        db.execute('DELETE FROM blog_sessions WHERE token_hash=%s', (hashlib.sha256(token.encode()).hexdigest(),))
    response.delete_cookie(COOKIE, path='/api')
    return {'ok': True}
