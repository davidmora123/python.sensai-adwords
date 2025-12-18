# Docker Setup para Sensai Ads

## 📋 Requisitos Previos

- Docker 20.10+
- Docker Compose 2.0+
- Variables de entorno configuradas

## 🚀 Construcción y Ejecución

### Opción 1: Usando Docker Compose (Recomendado)

1. **Crear archivo `.env`** con las variables necesarias:
```bash
# Database
BD_SQL=your_database
USER_SQL=your_user
PASSWORD_SQL=your_password
HOST_SQL=your_host
PORT_SQL=3306

# MongoDB
MONGO_HOST_SM=your_mongo_host
MONGO_USER_SM=your_mongo_user
MONGO_PORT_SM=27017
MONGO_PASS_SM=your_mongo_password

# Adwords
ADWORDS_CLIENT_ID_SM=your_client_id
ADWORDS_SECRET_SM=your_secret
ADWORDS_REDIRECT_URI=your_redirect_uri
ADWORDS_REFRESH_TOKEN=your_refresh_token
ADWORDS_CUSTOMER_ID=your_customer_id
DEV_TOKEN_ADWORDS=your_dev_token
VERSION_GA_ADWORDS=v15
TMP_PATH_ADWORDS=/tmp

# Email
EMAIL_HOST=smtp.example.com
EMAIL_HOST_USER=your_email
EMAIL_HOST_PASSWORD=your_password
EMAIL_PORT=587
EMAIL_USE_TLS=True
FROM_EMAIL=noreply@example.com

# Other
HOST=localhost
SECRET_KEY=your_secret_key_here
```

2. **Construir y ejecutar:**
```bash
docker-compose up --build
```

3. **Ejecutar migraciones:**
```bash
docker-compose exec web python manage.py migrate
```

4. **Crear superusuario:**
```bash
docker-compose exec web python manage.py createsuperuser
```

### Opción 2: Usando Docker directamente

1. **Construir la imagen:**
```bash
docker build -t sensai-adwords:latest .
```

2. **Ejecutar el contenedor:**
```bash
docker run -d \
  --name sensai-adwords \
  -p 8000:8000 \
  --env-file .env \
  -v $(pwd)/media:/app/media \
  -v $(pwd)/static:/app/static \
  sensai-adwords:latest
```

## 🔧 Comandos Útiles

### Ver logs
```bash
docker-compose logs -f web
```

### Ejecutar comandos Django
```bash
docker-compose exec web python manage.py <command>
```

### Acceder al shell del contenedor
```bash
docker-compose exec web bash
```

### Detener y eliminar
```bash
docker-compose down
```

### Reconstruir sin caché
```bash
docker-compose build --no-cache
```

## 📦 Características del Dockerfile

- ✅ **Multi-stage build** para imagen optimizada
- ✅ **Python 3.11** (moderno y compatible con Django 3.2)
- ✅ **Usuario no-root** para seguridad
- ✅ **Health checks** integrados
- ✅ **Solo dependencias necesarias** para Google Ads
- ✅ **Optimizado para producción** con uWSGI

## 🔍 Verificación

Una vez ejecutando, verifica que el servicio esté funcionando:

```bash
curl http://localhost:8000/admin/
```

## 📝 Notas

- El Dockerfile usa `requirements-adwords.txt` que contiene solo las dependencias necesarias
- La imagen final es ~200MB más pequeña que una imagen completa
- Se recomienda usar un reverse proxy (nginx) en producción
- Las variables de entorno son obligatorias para el funcionamiento

