from typing import Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, ConfigDict, Field, field_validator
from psycopg.errors import UniqueViolation
from psycopg.types.json import Jsonb

from .auth import require_origin, require_user
from .db import connect

router = APIRouter()
Preset = Literal['label', 'body', 'lead', 'subtitle', 'quote', 'title']


class Block(BaseModel):
    model_config = ConfigDict(extra='forbid')
    text: str = Field(max_length=20000)
    format: Preset = 'body'
    size: Preset = 'body'


class Card(BaseModel):
    text: str = Field(max_length=150)
    image: str = ''

    @field_validator('image')
    @classmethod
    def image_url(cls, value):
        return valid_image(value)


def valid_image(value):
    if not value:
        return ''
    prefix = '/api/imagens/'
    if not value.startswith(prefix):
        raise ValueError('Use uma imagem enviada pela API.')
    UUID(value[len(prefix):])
    return value


class Document(BaseModel):
    model_config = ConfigDict(extra='forbid')
    eyebrow: str = Field(default='', max_length=300)
    caption: str = Field(default='', max_length=1000)
    navigation: list[str] = Field(default_factory=list, max_length=8)
    tags: list[str] = Field(default_factory=list, max_length=20)
    image: str = ''
    # Compatibilidade com registros antigos; as miniaturas agora vêm das publicações.
    cards: list[Card] = Field(default_factory=list, max_length=8)
    blocks: list[Block] = Field(min_length=1, max_length=200)

    @field_validator('image')
    @classmethod
    def image_url(cls, value):
        return valid_image(value)

    @field_validator('navigation', 'tags')
    @classmethod
    def short_strings(cls, values):
        if any(len(value) > 150 for value in values):
            raise ValueError('Texto muito longo.')
        return values


class Article(BaseModel):
    model_config = ConfigDict(extra='forbid')
    slug: str = Field(pattern=r'^[a-z0-9]+(?:-[a-z0-9]+)*$', max_length=160)
    title: str = Field(min_length=1, max_length=250)
    summary: str = Field(max_length=2000)
    status: Literal['draft', 'published'] = 'draft'
    document: Document
    version: int = Field(default=1, ge=1)

    @field_validator('title')
    @classmethod
    def nonblank_title(cls, value):
        value = value.strip()
        if not value:
            raise ValueError('Informe um título.')
        return value


@router.get('/api/blog/artigos')
def public_articles(limit: int = Query(30, ge=1, le=100), offset: int = Query(0, ge=0)):
    with connect() as db:
        return db.execute("SELECT id,slug,title,summary,published_at,document->>'image' AS image FROM blog_articles WHERE status='published' ORDER BY published_at DESC LIMIT %s OFFSET %s", (limit, offset)).fetchall()


@router.get('/api/blog/artigos/{slug}')
def public_article(slug: str):
    with connect() as db:
        article = db.execute("SELECT id,slug,title,summary,document,published_at FROM blog_articles WHERE slug=%s AND status='published'", (slug,)).fetchone()
    if not article:
        raise HTTPException(404, 'Artigo não encontrado.')
    return article


@router.get('/api/blog/anteriores')
def previous_articles(before: UUID | None = None):
    with connect() as db:
        current = db.execute("SELECT id,published_at,created_at FROM blog_articles WHERE id=%s AND status='published'", (before,)).fetchone() if before else None
        params = []
        condition = ''
        if current:
            condition = ' AND (published_at,created_at,id)<(%s,%s,%s)'
            params = [current['published_at'], current['created_at'], current['id']]
        return db.execute("SELECT id,slug,title,coalesce(document->>'image','') AS image FROM blog_articles WHERE status='published'" + condition + ' ORDER BY published_at DESC,created_at DESC,id DESC LIMIT 12', params).fetchall()


@router.get('/api/artigos', dependencies=[Depends(require_user)])
def articles():
    with connect() as db:
        return db.execute('SELECT id,slug,title,status,version,updated_at FROM blog_articles ORDER BY updated_at DESC LIMIT 100').fetchall()


@router.get('/api/artigos/{article_id}', dependencies=[Depends(require_user)])
def article(article_id: UUID):
    with connect() as db:
        result = db.execute('SELECT * FROM blog_articles WHERE id=%s', (article_id,)).fetchone()
    if not result:
        raise HTTPException(404, 'Artigo não encontrado.')
    return result


@router.post('/api/artigos', status_code=201, dependencies=[Depends(require_origin), Depends(require_user)])
def create(body: Article):
    try:
        with connect() as db:
            return db.execute("INSERT INTO blog_articles(id,slug,title,summary,status,document,published_at) VALUES(%s,%s,%s,%s,%s,%s,CASE WHEN %s='published' THEN now() ELSE NULL END) RETURNING id,slug,version,status", (uuid4(), body.slug, body.title.strip(), body.summary, body.status, Jsonb(body.document.model_dump()), body.status)).fetchone()
    except UniqueViolation:
        raise HTTPException(409, 'Este endereço já está em uso.')


@router.put('/api/artigos/{article_id}', dependencies=[Depends(require_origin), Depends(require_user)])
def update(article_id: UUID, body: Article):
    try:
        with connect() as db:
            result = db.execute("UPDATE blog_articles SET slug=%s,title=%s,summary=%s,status=%s,document=%s,version=version+1,updated_at=now(),published_at=CASE WHEN %s='published' THEN coalesce(published_at,now()) ELSE NULL END WHERE id=%s AND version=%s RETURNING id,slug,version,status", (body.slug, body.title.strip(), body.summary, body.status, Jsonb(body.document.model_dump()), body.status, article_id, body.version)).fetchone()
    except UniqueViolation:
        raise HTTPException(409, 'Este endereço já está em uso.')
    if not result:
        raise HTTPException(409, 'O artigo foi alterado em outra aba ou removido. Reabra antes de salvar.')
    return result


@router.delete('/api/artigos/{article_id}', dependencies=[Depends(require_origin), Depends(require_user)])
def delete(article_id: UUID, version: int = Query(ge=1)):
    with connect() as db:
        result = db.execute('DELETE FROM blog_articles WHERE id=%s AND version=%s RETURNING id', (article_id, version)).fetchone()
    if not result:
        raise HTTPException(409, 'O artigo mudou. Atualize a listagem.')
    return {'ok': True}
