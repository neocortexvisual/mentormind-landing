"""Testes com PostgreSQL real. Exigem BLOG_TEST_DATABASE_URL com banco *_test."""
import os
import hashlib
import secrets
import unittest
from io import BytesIO
from uuid import uuid4

from psycopg.conninfo import conninfo_to_dict

if 'BLOG_TEST_DATABASE_URL' not in os.environ:
    raise RuntimeError('Defina BLOG_TEST_DATABASE_URL apontando para um banco de teste.')
if not conninfo_to_dict(os.environ['BLOG_TEST_DATABASE_URL']).get('dbname', '').endswith('_test'):
    raise RuntimeError('Os testes exigem um banco terminado em _test.')
os.environ['BLOG_DATABASE_URL'] = os.environ['BLOG_TEST_DATABASE_URL']
os.environ['BLOG_SECURE_COOKIES'] = 'false'
os.environ['BLOG_ORIGINS'] = 'http://testserver'

from fastapi.testclient import TestClient
from PIL import Image

from .auth import passwords
from .db import connect, migrate
from .main import app


class BlogAPI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        migrate()
        cls.user_id = uuid4()
        cls.email = f'{cls.user_id}@example.test'
        cls.password = secrets.token_urlsafe(24)
        cls.client_ip = 'qa-' + uuid4().hex
        cls.limited_email = f'{uuid4()}@example.test'
        with connect() as db:
            db.execute('INSERT INTO blog_users(id,email,password_hash) VALUES(%s,%s,%s)', (cls.user_id, cls.email, passwords.hash(cls.password)))

    @classmethod
    def tearDownClass(cls):
        with connect() as db:
            db.execute('DELETE FROM blog_users WHERE id=%s', (cls.user_id,))
            keys = ['ip:' + cls.client_ip, 'ip:' + cls.client_ip + '-expired', 'ip:' + cls.client_ip + '-limited', 'email:' + hashlib.sha256(cls.email.encode()).hexdigest(), 'email:' + hashlib.sha256(cls.limited_email.encode()).hexdigest()]
            db.execute('DELETE FROM blog_login_attempts WHERE key=ANY(%s)', (keys,))

    def test_authenticated_publication_and_security(self):
        with TestClient(app, client=(self.client_ip, 4000)) as client:
            origin = {'Origin': 'http://testserver'}
            self.assertEqual(client.get('/api/artigos').status_code, 401)
            self.assertEqual(client.post('/api/sessao', json={'email': self.email, 'password': self.password}).status_code, 403)
            self.assertEqual(client.post('/api/sessao', headers=origin, json={'email': self.email, 'password': 'wrong'}).status_code, 401)
            login = client.post('/api/sessao', headers=origin, json={'email': self.email, 'password': self.password})
            self.assertEqual(login.status_code, 200)
            self.assertIn('HttpOnly', login.headers['set-cookie'])
            self.assertIn('SameSite=strict', login.headers['set-cookie'])
            self.assertEqual(client.get('/api/sessao').status_code, 200)
            slug = 'teste-' + uuid4().hex
            body = {'slug': slug, 'title': 'Texto <script>alert(1)</script>', 'summary': "Teste ' de parâmetros", 'document': {'blocks': [{'text': 'Parágrafo', 'format': 'body', 'size': 'title'}]}, 'status': 'draft'}
            self.assertEqual(client.post('/api/artigos', json=body).status_code, 403)
            created = client.post('/api/artigos', headers=origin, json=body)
            self.assertEqual(created.status_code, 201, created.text)
            article_id = created.json()['id']
            try:
                self.assertEqual(client.get('/api/blog/artigos/' + slug).status_code, 404)
                self.assertEqual(client.post('/api/artigos', headers=origin, json=body).status_code, 409)
                invalid = {**body, 'document': {'blocks': [{'text': 'x', 'size': '1000px'}]}}
                self.assertEqual(client.put('/api/artigos/' + article_id, headers=origin, json=invalid).status_code, 422)
                png = BytesIO(); Image.new('RGB', (20, 20), 'red').save(png, format='PNG')
                upload = client.post('/api/imagens', headers=origin, files={'file': ('test.png', png.getvalue(), 'image/png')})
                self.assertEqual(upload.status_code, 201, upload.text)
                image_url = upload.json()['url']
                try:
                    self.assertEqual(client.get(image_url).content, png.getvalue())
                    self.assertEqual(client.post('/api/imagens', headers=origin, files={'file': ('bad.png', b'<svg/>', 'image/png')}).status_code, 422)
                    body['document']['image'] = image_url
                    body['status'] = 'published'
                    published = client.put('/api/artigos/' + article_id, headers=origin, json=body)
                    self.assertEqual(published.status_code, 200, published.text)
                    self.assertEqual(published.json()['version'], 2)
                    self.assertEqual(client.put('/api/artigos/' + article_id, headers=origin, json=body).status_code, 409)
                    public = client.get('/api/blog/artigos/' + slug)
                    self.assertEqual(public.status_code, 200)
                    self.assertEqual(public.json()['document']['blocks'][0]['size'], 'title')
                    self.assertTrue(any(a['slug'] == slug for a in client.get('/api/blog/artigos').json()))
                    body.update(status='draft', version=2)
                    self.assertEqual(client.put('/api/artigos/' + article_id, headers=origin, json=body).status_code, 200)
                    self.assertEqual(client.get('/api/blog/artigos/' + slug).status_code, 404)
                    self.assertEqual(client.delete('/api/artigos/' + article_id + '?version=2', headers=origin).status_code, 409)
                    self.assertEqual(client.delete('/api/artigos/' + article_id + '?version=3', headers=origin).status_code, 200)
                finally:
                    with connect() as db:
                        db.execute('DELETE FROM blog_images WHERE id=%s', (image_url.rsplit('/', 1)[1],))
                self.assertEqual(client.delete('/api/sessao', headers=origin).status_code, 200)
                self.assertEqual(client.get('/api/artigos').status_code, 401)
            finally:
                with connect() as db:
                    db.execute('DELETE FROM blog_articles WHERE id=%s', (article_id,))

    def test_limits_and_expired_session(self):
        origin = {'Origin': 'http://testserver'}
        with TestClient(app, client=(self.client_ip + '-expired', 4000)) as client:
            self.assertEqual(client.post('/api/sessao', headers=origin, json={'email': self.email, 'password': self.password}).status_code, 200)
            self.assertEqual(client.post('/api/imagens', headers=origin, files={'file': ('large.png', b'x' * (5 * 1024 * 1024 + 1), 'image/png')}).status_code, 413)
            self.assertEqual(client.post('/api/artigos', headers={**origin, 'Content-Type': 'application/json'}, content=b'x' * (7 * 1024 * 1024)).status_code, 413)
            with connect() as db:
                db.execute("UPDATE blog_sessions SET expires_at=now()-interval '1 second' WHERE user_id=%s", (self.user_id,))
            self.assertEqual(client.get('/api/artigos').status_code, 401)
        email = self.limited_email
        with TestClient(app, client=(self.client_ip + '-limited', 4000)) as client:
            for _ in range(15):
                self.assertEqual(client.post('/api/sessao', headers=origin, json={'email': email, 'password': 'incorrect'}).status_code, 401)
            self.assertEqual(client.post('/api/sessao', headers=origin, json={'email': email, 'password': 'incorrect'}).status_code, 429)

    def test_previous_articles_inherit_cover(self):
        from psycopg.types.json import Jsonb
        ids = [uuid4() for _ in range(4)]
        names = ['previous', 'current', 'newer', 'draft']
        with connect() as db:
            for identifier, name, minutes in zip(ids, names, [-10, -5, -1, -20]):
                db.execute("INSERT INTO blog_articles(id,slug,title,summary,status,document,published_at) VALUES(%s,%s,%s,'',%s,%s,now()+(%s*interval '1 minute'))", (identifier, 'qa-' + str(identifier), name, 'draft' if name == 'draft' else 'published', Jsonb({'image': '/api/imagens/' + str(identifier)}), minutes))
        try:
            with TestClient(app) as client:
                rows = client.get('/api/blog/anteriores', params={'before': str(ids[1])}).json()
                self.assertTrue(any(row['id'] == str(ids[0]) and row['image'] == '/api/imagens/' + str(ids[0]) for row in rows))
                self.assertFalse(any(row['id'] in {str(value) for value in ids[1:]} for row in rows))
        finally:
            with connect() as db:
                db.execute('DELETE FROM blog_articles WHERE id=ANY(%s::uuid[])', (ids,))


if __name__ == '__main__':
    unittest.main()
