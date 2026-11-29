# Escudo Vecinal — Monorepo

Escudo Vecinal reúne la aplicación web y su API en un único repositorio.

## Estructura

- `index.html`, `assets/`, `modulo_*.json`: frontend web estático.
- `backend/apps/api/`: API FastAPI.
- `backend/docs/`: contrato de API y documentación institucional.
- `backend/supabase/migrations/`: migraciones SQL.

## Desarrollo local

### Frontend
El frontend es estático. Se puede abrir `index.html` o servir la raíz con cualquier servidor estático. La URL de API actualmente configurada en el frontend es el servicio Render existente.

### Backend (Python 3.11+ recomendado)
Desde la raíz del repositorio:

```bash
cd backend/apps/api
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

La API queda disponible en `http://localhost:8000`; documentación interactiva en `/docs` y salud en `/api/health`.

Copiar `.env.example` a `.env` y completar las credenciales necesarias. Nunca subir secretos.

## Despliegue

### Vercel (frontend)
- Root Directory: raíz del repositorio.
- Framework Preset: Other.
- No requiere build si se sirve el HTML estático.

### Render (backend)
Para adaptar el servicio backend existente al monorepo:
- Root Directory: `backend/apps/api`.
- Build Command: `pip install -r requirements.txt`.
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
- Health Check Path: `/api/health`.

Configurar en Render las variables listadas en `.env.example`. Mantener la URL pública del backend que consume el frontend, o actualizar el endpoint del frontend coordinadamente si cambia.

## Supabase

Las migraciones están en `backend/supabase/migrations/`. No ejecutarlas a ciegas: comparar primero con el esquema existente y confirmar qué migraciones ya fueron aplicadas.

## Seguridad

- No versionar `.env`, tokens, claves privadas ni credenciales.
- `SUPABASE_SERVICE_ROLE_KEY` solo en el backend.
- El panel municipal requiere habilitación institucional activa.
- Las métricas aplican umbral mínimo mediante `K_MIN`.

## Estado del repositorio

El frontend y backend están consolidados en esta rama. La consolidación no cambia automáticamente la configuración de Vercel, Render ni Supabase.
