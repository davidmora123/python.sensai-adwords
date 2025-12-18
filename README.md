# Sensai Ads

Fork de Sensai Web enfocado exclusivamente en el módulo de Google Ads (Adwords).

## 📋 Descripción

Este proyecto es una versión refactorizada de Sensai Web que mantiene solo el módulo de Adwords y sus dependencias mínimas necesarias para funcionar.

## 🎯 Características

- ✅ Módulo completo de Google Ads (Adwords)
- ✅ Autenticación y autorización
- ✅ Modelos base y utilidades
- ✅ Integración con MongoDB
- ✅ API REST completa para gestión de campañas de Adwords

## 🚀 Inicio Rápido

### Requisitos

- Python 3.9.6
- MySQL
- MongoDB
- Docker (opcional)

### Instalación

1. **Clonar el repositorio:**
```bash
git clone <url-del-repositorio>
cd python.sensai.aplazo.sensaiAds
```

2. **Crear entorno virtual:**
```bash
python3.9 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

3. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

4. **Configurar variables de entorno:**
```bash
cp .env.sample .env
# Editar .env con tus credenciales
```

5. **Ejecutar migraciones:**
```bash
python manage.py migrate
```

6. **Crear superusuario:**
```bash
python manage.py createsuperuser
```

7. **Ejecutar servidor:**
```bash
python manage.py runserver
```

## 🐳 Docker

Ver [DOCKER.md](DOCKER.md) para instrucciones completas de Docker.

```bash
docker-compose up --build
```

## 📡 API Endpoints

### Adwords

- `GET /adwords/update-data` - Actualizar datos de Adwords
- `GET /adwords/get-data` - Obtener datos de Adwords
- `GET /adwords/customers` - Listar clientes
- `GET /adwords/get-campaigns` - Listar campañas
- `GET /adwords/get-reports` - Obtener reportes

Ver [CURL_EXAMPLES.md](CURL_EXAMPLES.md) para ejemplos completos.

## 📦 Módulos Incluidos

- `sensai.apps.adwords` - Módulo principal de Google Ads
- `sensai.apps.base` - Modelos base y utilidades
- `sensai.apps.sensaiauth` - Autenticación
- `sensai.apps.utils` - Utilidades (MongoDB, fechas, conversión de moneda)

## 🔧 Configuración

Las variables de entorno principales son:

- `BD_SQL`, `USER_SQL`, `PASSWORD_SQL`, `HOST_SQL`, `PORT_SQL` - MySQL
- `MONGO_HOST_SM`, `MONGO_USER_SM`, `MONGO_PASS_SM`, `MONGO_PORT_SM` - MongoDB
- `ADWORDS_CLIENT_ID_SM`, `ADWORDS_SECRET_SM`, `ADWORDS_REDIRECT_URI` - Google Ads API
- `DJANGO_SETTINGS_MODULE` - Configuración de Django (production/develop/local)

## 📝 Notas

- Este proyecto fue refactorizado desde Sensai Web, eliminando ~76% del código original
- Mantiene solo lo necesario para el módulo Adwords
- Compatible con Python 3.9.6 y Django 3.0.4

## 📄 Licencia

[Especificar licencia]

