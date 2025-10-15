# Autores

- Juan José García Urrego
- Miguel Ángel Colorado Castaño
- David Guerra Morales


# Bookshare API (Flask + MySQL)

API REST para consultar el catálogo, reseñas, clubes, intercambios y órdenes de la BD **bookshare** (MySQL 8.0+).

## Estructura

```
bookshare-flask/
├─ app.py
├─ requirements.txt
├─ .env.example
└─ bookshare_api/
   ├─ __init__.py
   ├─ database.py
   ├─ utils.py
   └─ routes/
      ├─ catalogo.py
      ├─ libros.py
      ├─ resenas.py
      ├─ clubes.py
      ├─ intercambios.py
      ├─ ordenes.py
      └─ reportes.py
```

## Requisitos previos

- Python 3.10+
- MySQL 8.0+ con el esquema cargado (usar el sql de la entrega anterior `bookshare_script.sql`)
- (Opcional) entorno virtual `venv`

## Configuración

1. Crea un archivo `.env` en la raíz del proyecto (junto a `app.py`) tomando como base `.env.example`:

```
DB_HOST=localhost
DB_PORT=3306
DB_USER=bookshare_user
DB_PASSWORD=your_secret_password
DB_NAME=bookshare
FLASK_ENV=development
FLASK_DEBUG=1
PORT=8000
```

2. Instala dependencias:

```bash
pip install -r requirements.txt
```

## Ejecución

```bash
python app.py
```

El API quedará expuesto en `http://localhost:8000` (puerto configurable con `PORT`).

## Endpoints

- **Healthcheck**
  - `GET /api/health`

- **1) Publicados (catálogo activo, ordenados por título)**
  - `GET /api/catalogo/publicados`

- **2) Intercambio por ciudad**
  - `GET /api/catalogo/intercambio?ciudad=Medellín`

- **3) Buscar libros (FULLTEXT en obra)**
  - `GET /api/libros/buscar?q=Sherlock`
  - `GET /api/libros/buscar?autor=Gabriel&titulo=amor`

- **4) Buscar reseñas dentro de un libro (FULLTEXT)**
  - `GET /api/libros/{id_libro}/resenas/buscar?q=maestra`

- **5) Reseñas de un libro + promedio**
  - `GET /api/libros/{id_libro}/resenas`

- **6) Clubes activos con sus miembros**
  - `GET /api/clubes/activos`

- **7) Intercambios pendientes recibidos por usuario**
  - `GET /api/intercambios/pendientes?usuario_receptor_id=3`

- **8) Órdenes de compra de un usuario**
  - `GET /api/ordenes?usuario_id=3`

- **9) Top usuarios por número de reseñas**
  - `GET /api/resenas/top-usuarios?limit=10`

- **10) Libros más intercambiados (rango de fechas)**
  - `GET /api/intercambios/top-libros?desde=2025-09-01&hasta=2025-10-31&limit=10`

- **11) Libros en venta por rango de precios**
  - `GET /api/catalogo/venta?min=50000&max=150000`

- **12) Top libros mejor valorados (consulta adicional)**
  - `GET /api/reportes/top-rated?min_resenas=2&limit=10`

## Notas

- Todas las respuestas tienen formato
  ```json
  {"ok": true, "data": ...}
  ```
  y errores como
  ```json
  {"ok": false, "error": {"message": "..."}}
  ```

- El proyecto usa SQLAlchemy **Core** con `PyMySQL` (sin ORM) y un *connection-per-request* sencillo.

- Los `DECIMAL` se devuelven como `float` y las fechas en ISO-8601.

- Los índices FULLTEXT de tu script (`obra` y `resena`) son aprovechados por los endpoints de búsqueda.

## Pruebas rápidas (curl)

```bash
curl http://localhost:8000/api/health
curl http://localhost:8000/api/catalogo/publicados
curl "http://localhost:8000/api/catalogo/intercambio?ciudad=Medellín"
curl "http://localhost:8000/api/libros/buscar?q=Sherlock"
curl "http://localhost:8000/api/libros/2/resenas/buscar?q=maestra"
curl "http://localhost:8000/api/libros/2/resenas"
curl "http://localhost:8000/api/clubes/activos"
curl "http://localhost:8000/api/intercambios/pendientes?usuario_receptor_id=3"
curl "http://localhost:8000/api/ordenes?usuario_id=3"
curl "http://localhost:8000/api/resenas/top-usuarios?limit=5"
curl "http://localhost:8000/api/intercambios/top-libros?desde=2025-09-01&hasta=2025-10-31&limit=5"
curl "http://localhost:8000/api/catalogo/venta?min=30000&max=60000"
curl "http://localhost:8000/api/reportes/top-rated?min_resenas=2&limit=5"
```

## Seguridad básica

- Este proyecto es **solo lectura** para reportes/consultas. No expone endpoints de escritura/autenticación.
