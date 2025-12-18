# Comandos cURL para probar endpoints de Adwords

## Configuración base
```bash
# URL base (ajusta el puerto si es necesario)
BASE_URL="http://localhost:8000"
# O si usas docker-compose
BASE_URL="http://localhost:8000"
```

## 1. Update Adwords Data (GET) - No requiere autenticación
```bash
curl -X GET "${BASE_URL}/adwords/update-data" \
  -H "Content-Type: application/json" \
  -v
```

## 2. Get Adwords Data (GET) - Requiere autenticación
```bash
# Primero obtén un token JWT (ver sección de autenticación)
curl -X GET "${BASE_URL}/adwords/get-data" \
  -H "Authorization: JWT <tu_token_jwt>" \
  -H "Content-Type: application/json" \
  -v
```

## 3. Install Adwords (POST) - Requiere autenticación
```bash
curl -X POST "${BASE_URL}/adwords/install" \
  -H "Authorization: JWT <tu_token_jwt>" \
  -H "Content-Type: application/json" \
  -v
```

## 4. Get Customers (GET) - Requiere autenticación
```bash
curl -X GET "${BASE_URL}/adwords/customers" \
  -H "Authorization: JWT <tu_token_jwt>" \
  -H "Content-Type: application/json" \
  -v
```

## 5. Get Conversion Types (GET) - Requiere autenticación
```bash
curl -X GET "${BASE_URL}/adwords/conversion-types" \
  -H "Authorization: JWT <tu_token_jwt>" \
  -H "Content-Type: application/json" \
  -v
```

## 6. Get Campaigns (GET) - Requiere autenticación
```bash
curl -X GET "${BASE_URL}/adwords/get-campaigns" \
  -H "Authorization: JWT <tu_token_jwt>" \
  -H "Content-Type: application/json" \
  -v
```

## 7. Get Reports (GET) - Requiere autenticación
```bash
curl -X GET "${BASE_URL}/adwords/get-reports?report=campaigns&start_date=2024-01-01&end_date=2024-12-31" \
  -H "Authorization: JWT <tu_token_jwt>" \
  -H "Content-Type: application/json" \
  -v
```

## 8. Get Locations (GET) - ViewSet, no requiere autenticación
```bash
curl -X GET "${BASE_URL}/adwords/locations/" \
  -H "Content-Type: application/json" \
  -v
```

## 9. Obtener Token JWT (Login)
```bash
# Login para obtener token
curl -X POST "${BASE_URL}/auth/user/login/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "tu_email@example.com",
    "password": "tu_password"
  }' \
  -v
```

## 10. Ejemplo completo con autenticación
```bash
# Paso 1: Login
TOKEN=$(curl -s -X POST "${BASE_URL}/auth/user/login/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "tu_email@example.com",
    "password": "tu_password"
  }' | jq -r '.token')

# Paso 2: Usar el token
curl -X GET "${BASE_URL}/adwords/update-data" \
  -H "Authorization: JWT ${TOKEN}" \
  -H "Content-Type: application/json" \
  -v
```

## Endpoints disponibles (sin autenticación)
- `GET /adwords/update-data` - UpdateAdwordsDataView (permissions.AllowAny)
- `GET /adwords/locations/` - LocationViewSet

## Endpoints que requieren autenticación
- `GET /adwords/get-data` - GetAdwordsDataView
- `POST /adwords/install` - InstallAdwordsView
- `GET /adwords/customers` - CustomersView
- `GET /adwords/conversion-types` - ConversionTypes
- `GET /adwords/get-campaigns` - CampaignView
- `GET /adwords/get-reports` - ReportsView
- Y muchos más...

## Nota importante
El endpoint `/adwords/update-data` actualmente tiene `permissions.AllowAny`, por lo que no requiere autenticación. Sin embargo, internamente usa un usuario hardcodeado (`User.objects.get(id=1881)`), así que asegúrate de que ese usuario exista en la base de datos.

