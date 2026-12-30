import logging

import psycopg
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from . import artigos, auth, imagens
from .db import connect

app = FastAPI(title='MentorMind Blog', docs_url=None, redoc_url=None, openapi_url=None)
app.include_router(auth.router)
app.include_router(artigos.router)
app.include_router(imagens.router)


class BodyLimitMiddleware:
    """Limita o corpo antes dos parsers, inclusive transferências sem Content-Length."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        body = bytearray()
        while True:
            message = await receive()
            if message['type'] == 'http.disconnect':
                return
            chunk = message.get('body', b'')
            if len(body) + len(chunk) > 6 * 1024 * 1024:
                response = JSONResponse({'detail': 'Requisição muito grande.'}, status_code=413, headers={'Cache-Control': 'no-store'})
                return await response(scope, receive, send)
            body.extend(chunk)
            if not message.get('more_body', False):
                break
        delivered = False

        async def replay():
            nonlocal delivered
            if not delivered:
                delivered = True
                return {'type': 'http.request', 'body': bytes(body), 'more_body': False}
            return await receive()

        await self.app(scope, replay, send)


app.add_middleware(BodyLimitMiddleware)


@app.middleware('http')
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers['X-Content-Type-Options'] = 'nosniff'
    response.headers.setdefault('Cache-Control', 'no-store')
    return response


@app.exception_handler(psycopg.Error)
async def database_error(request: Request, exc: psycopg.Error):
    logging.error('Falha PostgreSQL na API do blog (%s)', type(exc).__name__)
    return JSONResponse({'detail': 'Banco indisponível. Tente novamente.'}, status_code=503)


@app.get('/api/health')
def health():
    with connect() as db:
        db.execute('SELECT 1')
    return {'ok': True}
