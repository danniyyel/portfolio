# django_portfolio

Portafolio web (`portfolio` + `blog`) y API REST (`api`) con Django, DRF, Simple JWT y Django Guardian.

## Instalación local

```bash
python -m venv venv
# Windows PowerShell: .\venv\Scripts\Activate.ps1
# Linux/Mac/Git Bash: source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
python verificar.py            # makemigrations, migrate, check y pruebas
python manage.py createsuperuser
python manage.py runserver
```

## Endpoints

La API devuelve JSON salvo cuando se indica Markdown. Las rutas de lectura son
públicas. Para crear, actualizar o borrar recursos protegidos se envía
`Authorization: Bearer <access-token>`. Las escrituras requieren
`Content-Type: application/json` (las imágenes se pueden omitir).

### Autenticación JWT

| Método y ruta | Headers | Body de ejemplo | Respuesta `200` |
|---|---|---|---|
| `GET /api/` | Ninguno | Sin body | Índice JSON con enlaces a los recursos `projects` y `posts` |
| `POST /api/token/` | `Content-Type: application/json` | `{"username":"ana","password":"<contraseña>"}` | `{"refresh":"<refresh-token>","access":"<access-token>"}` |
| `POST /api/token/refresh/` | `Content-Type: application/json` | `{"refresh":"<refresh-token>"}` | `{"access":"<nuevo-access-token>"}` |

Ejemplo para usar el access token:

```http
Authorization: Bearer <access-token>
```

### Proyectos

| Método y ruta | Headers | Body de ejemplo | Respuesta |
|---|---|---|---|
| `GET /api/projects/` | Ninguno | Sin body | `200`: lista de proyectos |
| `POST /api/projects/` | JWT + `Content-Type: application/json` | `{"title":"Portfolio API","description":"API Django","technology":"Python / Django","url":"https://example.com"}` | `201`: proyecto creado y asignado al usuario autenticado |
| `GET /api/projects/<id>/` | Ninguno | Sin body | `200`: proyecto |
| `PUT /api/projects/<id>/` | JWT + `Content-Type: application/json` | `{"title":"Portfolio API","description":"API actualizada","technology":"Django REST","url":"https://example.com"}` | `200`: proyecto actualizado |
| `PATCH /api/projects/<id>/` | JWT + `Content-Type: application/json` | `{"title":"Nuevo título"}` | `200`: proyecto actualizado |
| `DELETE /api/projects/<id>/` | JWT | Sin body | `204`: eliminado |

Las escrituras sobre un proyecto solo las puede realizar su dueño, un
superusuario o un usuario con el permiso de objeto correspondiente de Guardian.

Ejemplo de objeto devuelto:

```json
{
  "id": 1,
  "title": "Portfolio API",
  "description": "API Django",
  "technology": "Python / Django",
  "image": null,
  "url": "https://example.com",
  "owner_username": "ana",
  "created_at": "2026-01-15T12:00:00Z"
}
```

### Artículos del blog

| Método y ruta | Headers | Body de ejemplo | Respuesta |
|---|---|---|---|
| `GET /api/posts/` | Ninguno | Sin body | `200`: lista de artículos |
| `POST /api/posts/` | JWT + `Content-Type: application/json` | `{"title":"Novedades","description":"Contenido del artículo","date":"2026-01-15"}` | `201`: artículo creado |
| `GET /api/posts/<id>/` | Ninguno | Sin body | `200`: artículo |
| `PUT /api/posts/<id>/` | JWT + `Content-Type: application/json` | `{"title":"Novedades","description":"Contenido actualizado","date":"2026-01-15"}` | `200`: artículo actualizado |
| `PATCH /api/posts/<id>/` | JWT + `Content-Type: application/json` | `{"title":"Nuevo título"}` | `200`: artículo actualizado |
| `DELETE /api/posts/<id>/` | JWT | Sin body | `204`: eliminado |

Cualquier usuario autenticado puede modificar artículos. Ejemplo de respuesta:

```json
{"id": 1, "title": "Novedades", "description": "Contenido del artículo", "image": null, "date": "2026-01-15"}
```

### Integración e innovación

| Método y ruta | Headers | Body/Parámetros | Respuesta |
|---|---|---|---|
| `GET /api/external/ubicacion/?q=Santiago%2C%20Chile` | Ninguno | `q` es la dirección a geocodificar; si se omite usa Santiago, Chile | `200`: proveedor, estado y coordenadas; sin `EXTERNAL_API_KEY` devuelve `status: MISSING_API_KEY`; error del proveedor devuelve `502` |
| `GET /api/innovation/cv-summary/` | Ninguno | Sin body | `200`: resumen JSON del portafolio, artículos y frecuencia tecnológica |
| `GET /api/innovation/cv-summary/?output=markdown` | Ninguno | Sin body | `200`, `Content-Type: text/markdown`: el mismo resumen como Markdown |

Ejemplo de respuesta de geocodificación:

```json
{
  "provider": "Google Maps Geocoding API",
  "status": "OK",
  "formatted_address": "Santiago, Chile",
  "location": {"lat": -33.45, "lng": -70.66},
  "place_id": "<place-id>"
}
```

Ejemplo de respuesta JSON de innovación:

```json
{
  "perfil": "Desarrollador Backend Python & Django",
  "total_proyectos": 1,
  "total_articulos_blog": 1,
  "stack_tecnologico_frecuencia": {"Python / Django": 1},
  "proyectos_destacados": [
    {"titulo": "Portfolio API", "tecnologia": "Python / Django", "url": "https://example.com"}
  ],
  "seguridad_implementada": [
    "JWT Stateless Authentication (Simple JWT)",
    "Object-Level Permissions (Django Guardian)",
    "Rate Limiting / Throttling (DRF)"
  ]
}
```

Un error de validación devuelve `400`; credenciales JWT inválidas o una
petición sin JWT a una escritura protegida devuelve `401`; falta de permisos
devuelve `403`; un recurso inexistente devuelve `404`; exceder el límite
devuelve `429`. Límites: 20 peticiones por minuto sin autenticar y 100 por
hora autenticado.

## Despliegue en Render

Antes de subir el repositorio:

1. Ejecuta `python verificar.py` y sube las migraciones generadas (`portfolio/migrations/`, `blog/migrations/`). `build.sh` no las crea.
2. Da permiso de ejecución en Git: `git add build.sh` y `git update-index --chmod=+x build.sh`.
3. Opcional: fija versiones exactas con `pip freeze > requirements.txt`, usando la misma versión de Python que en Render.

Configuración del servicio:

- **Build Command**: `./build.sh`
- **Start Command**: `gunicorn django_portfolio.wsgi`
- **Variables de entorno**: `DATABASE_URL` (URL interna de PostgreSQL), `SECRET_KEY` (clave aleatoria segura), `EXTERNAL_API_KEY` (opcional, clave de Google Maps), `PYTHON_VERSION=3.11.9` (versión probada). Render proporciona `RENDER` y `RENDER_EXTERNAL_HOSTNAME`.

La aplicación aplica HSTS al host servido. No habilita `includeSubDomains` ni
`preload` por defecto: actívalos solo después de confirmar que todos los
subdominios afectados usan HTTPS.

El superusuario de producción se puede crear desde tu equipo, ejecutando `createsuperuser`
con `DATABASE_URL` apuntando a la URL externa de la base de datos.

## Limitación: imágenes en producción

Las imágenes subidas (`media/`) solo se sirven en desarrollo. En Render necesitan un
almacenamiento externo (por ejemplo, S3 o Cloudinary).
