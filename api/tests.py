import secrets
from unittest import mock

import requests
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import LiveServerTestCase, override_settings
from guardian.shortcuts import assign_perm
from rest_framework.test import APITestCase

from blog.models import Post
from portfolio.models import Project

CLAVE = secrets.token_urlsafe(24)
API_KEY_DE_PRUEBA = secrets.token_urlsafe(32)


class ServidorTests(LiveServerTestCase):
    """Levanta un servidor HTTP real y recorre los endpoints principales."""

    def setUp(self):
        cache.clear()  # reinicia los contadores de throttling
        User.objects.create_user('ana', password=CLAVE)

    def test_endpoints_principales(self):
        for ruta in ('/', '/blog/', '/api/projects/', '/api/innovation/cv-summary/'):
            with self.subTest(ruta=ruta):
                r = requests.get(self.live_server_url + ruta, timeout=10)
                self.assertEqual(r.status_code, 200)
        r = requests.post(
            self.live_server_url + '/api/token/',
            json={'username': 'ana', 'password': CLAVE},
            timeout=10,
        )
        self.assertEqual(r.status_code, 200)
        self.assertIn('access', r.json())
        self.assertIn('refresh', r.json())


class ApiTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.ana = User.objects.create_user('ana', password=CLAVE)
        self.beto = User.objects.create_user('beto', password=CLAVE)

    def autenticar(self, usuario):
        r = self.client.post('/api/token/', {'username': usuario.username, 'password': CLAVE})
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {r.data['access']}")

    def crear_proyecto(self):
        self.autenticar(self.ana)
        r = self.client.post('/api/projects/', {'title': 'Demo', 'description': 'Prueba'})
        self.assertEqual(r.status_code, 201)
        return Project.objects.get(pk=r.data['id'])

    def test_crear_sin_token_es_rechazado(self):
        r = self.client.post('/api/projects/', {'title': 'X', 'description': 'Y'})
        self.assertEqual(r.status_code, 401)

    def test_refrescar_token_jwt(self):
        token = self.client.post('/api/token/', {'username': 'ana', 'password': CLAVE})
        respuesta = self.client.post('/api/token/refresh/', {'refresh': token.data['refresh']})
        self.assertEqual(respuesta.status_code, 200)
        self.assertIn('access', respuesta.data)

    def test_creador_recibe_permisos_de_objeto(self):
        proyecto = self.crear_proyecto()
        self.assertEqual(proyecto.owner, self.ana)
        self.assertTrue(self.ana.has_perm('portfolio.change_project', proyecto))
        self.assertTrue(self.ana.has_perm('portfolio.delete_project', proyecto))

    def test_otro_usuario_no_puede_editar_ni_borrar(self):
        url = f'/api/projects/{self.crear_proyecto().pk}/'
        self.autenticar(self.beto)
        self.assertEqual(self.client.patch(url, {'title': 'Z'}).status_code, 403)
        self.assertEqual(self.client.delete(url).status_code, 403)

    def test_permiso_de_edicion_no_permite_borrar(self):
        proyecto = self.crear_proyecto()
        assign_perm('portfolio.change_project', self.beto, proyecto)
        url = f'/api/projects/{proyecto.pk}/'
        self.autenticar(self.beto)
        self.assertEqual(self.client.patch(url, {'title': 'Z'}).status_code, 200)
        self.assertEqual(self.client.delete(url).status_code, 403)

    def test_paginas_con_contenido(self):
        self.crear_proyecto()
        post = Post.objects.create(title='Hola', description='Texto')
        self.client.credentials()
        self.assertContains(self.client.get('/'), 'Demo')
        self.assertContains(self.client.get('/blog/'), 'Hola')
        self.assertContains(self.client.get(f'/blog/{post.pk}/'), 'Texto')

    def test_cv_en_markdown(self):
        self.crear_proyecto()
        r = self.client.get('/api/innovation/cv-summary/?output=markdown')
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r['Content-Type'].startswith('text/markdown'))
        self.assertIn('**Demo**', r.content.decode())

    @override_settings(EXTERNAL_API_KEY='')
    def test_ubicacion_sin_api_key(self):
        r = self.client.get('/api/external/ubicacion/')
        self.assertEqual(r.data['status'], 'MISSING_API_KEY')

    @override_settings(EXTERNAL_API_KEY=API_KEY_DE_PRUEBA)
    def test_error_externo_no_expone_la_api_key(self):
        error = requests.HTTPError(
            f'403 for url: https://maps.example/?key={API_KEY_DE_PRUEBA}'
        )
        with mock.patch('api.services.requests.get', side_effect=error):
            r = self.client.get('/api/external/ubicacion/')
        self.assertEqual(r.status_code, 502)
        self.assertNotIn(API_KEY_DE_PRUEBA, r.content.decode())
