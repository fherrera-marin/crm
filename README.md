# CRM básico

Gestión de clientes para un equipo comercial, hecha con Django. Los comerciales llevan su cartera y registran sus interacciones (llamadas, correos, reuniones, notas); los responsables ven toda la cartera, reasignan clientes y consultan estadísticas.

Proyecto 6 del máster Fullstack.

**Enlace público:** pendiente del despliegue en Render.

## Funcionalidades

- CRUD de clientes, empresas e interacciones.
- Cada cliente tiene un comercial asignado; un comercial solo ve sus clientes.
- Buscador por nombre, email o empresa, combinable con filtros por estado, empresa y comercial.
- Estadísticas con gráficas: clientes por estado e interacciones de los últimos 6 meses.
- Exportación a CSV y Excel de lo que se está viendo en el listado.

## Tecnologías

Django 6, PostgreSQL, Bootstrap 5, SCSS, django-crispy-forms, Chart.js y openpyxl. En producción: Gunicorn y WhiteNoise en Render.

## Ejecutar en local

Requisitos: Python 3.12, Docker y Node (solo para recompilar los estilos).

```bash
cd backend
cp .env.example .env          # y cambia SECRET_KEY y la contraseña de la base de datos
cd ..
docker compose up -d          # PostgreSQL en el puerto 5433

cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed         # datos de prueba
python manage.py runserver
```

Para recompilar los estilos tras cambiar `backend/static/scss/`:

```bash
npm install
npm run sass          # compila una vez
npm run sass:watch    # recompila al guardar
```

Tests: `python manage.py test` desde `backend/`.

## Despliegue en Render

1. Crear una base de datos **PostgreSQL** (plan Free, región Frankfurt).
2. Crear un **Web Service** desde el repositorio de GitHub, en la misma región:
   - Root Directory: `backend`
   - Build Command: `./build.sh`
   - Start Command: `gunicorn config.wsgi:application`
3. Variables de entorno del Web Service:

| Variable | Valor |
|---|---|
| `SECRET_KEY` | Una clave nueva, distinta de la local |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | El dominio asignado, p. ej. `crm-xxxx.onrender.com` |
| `CSRF_TRUSTED_ORIGINS` | El mismo dominio con `https://` |
| `DATABASE_URL` | La URL **interna** de la base de datos de Render |
| `PYTHON_VERSION` | `3.12.3` |
| `DEMO_MODE` | `True`, para que quien abra el enlace entre directamente como responsable |

4. Crear el superusuario y los datos de prueba desde el ordenador local, contra la URL **externa** de la base de datos y solo para ese comando:

```bash
DATABASE_URL="url-externa" python manage.py createsuperuser
DATABASE_URL="url-externa" python manage.py seed
```

Las URLs de la base de datos llevan la contraseña: no se comparten ni se suben a Git.

**Limitaciones del plan gratuito:** la web se duerme tras 15 minutos sin visitas y tarda alrededor de un minuto en despertar; la base de datos gratuita caduca a los 30 días; el disco es efímero.

## Usuarios de prueba

Los crea `python manage.py seed`. En la versión desplegada (`DEMO_MODE=True`) se entra directamente como `lmendez`; para probar otro usuario, cerrar sesión y entrar con sus datos.

| Usuario | Rol | Contraseña |
|---|---|---|
| `lmendez` | Responsable (con acceso al admin para gestionar usuarios) | `Gestion-Crm-2026` |
| `jruiz` | Comercial | `Ventas-Crm-2026` |
| `acastro` | Comercial | `Ventas-Crm-2026` |
| `pnavarro` | Comercial | `Ventas-Crm-2026` |
