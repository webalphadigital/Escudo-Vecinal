# Escudo Vecinal — Monorepo

Este repositorio reúne el frontend y el backend del producto.

## Estructura

- `/`: frontend web (HTML, assets y módulos educativos).
- `backend/apps/api`: API FastAPI.
- `backend/docs`: documentación del backend y del acceso institucional.
- `backend/supabase/migrations`: migraciones SQL de Supabase.

## Desarrollo local

### Frontend
Abrir el proyecto raíz con un servidor estático o configurar el despliegue web existente.

### Backend
```bash
cd backend/apps/api
python -m venv .venv
# Activar el entorno virtual según el sistema operativo
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Configurar las variables de entorno del backend a partir de la documentación. No subir archivos `.env`, claves privadas ni credenciales.

## Base de datos

Las migraciones están en `backend/supabase/migrations`. Revisar el estado de Supabase antes de ejecutar migraciones; no se aplican automáticamente.

## Estado

El frontend y backend se consolidan en un solo repositorio Git. Los despliegues y servicios existentes no se modifican por esta consolidación.
