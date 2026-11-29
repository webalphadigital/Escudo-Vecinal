# Backend Escudo Vecinal (FastAPI + Supabase + Resend)

Esta carpeta contiene la API del monorepo. Los comandos siguientes se ejecutan desde `backend/apps/api`.

## Requisitos
- Python 3.11 o superior.
- Proyecto Supabase.
- Variables de entorno configuradas (ver `.env.example`).

## Ejecutar localmente

Desde la raíz del repositorio:

```bash
cd backend/apps/api
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload --port 8000
```

- Salud: `http://localhost:8000/api/health`
- Swagger: `http://localhost:8000/docs`

## Variables de entorno

Copiar el archivo `.env.example` a `.env` y completar los valores. Las credenciales de Supabase y las claves de proveedores solo se configuran en el backend. Nunca incluir `SUPABASE_SERVICE_ROLE_KEY` en el frontend.

## Supabase

Las migraciones se encuentran en `backend/supabase/migrations/`. Antes de aplicar una migración en un proyecto existente, revisar el esquema actual y el historial de migraciones para evitar ejecutar cambios duplicados.

## Pruebas

```bash
pytest -q
```

## Render

- Root Directory: `backend/apps/api`
- Build Command: `pip install -r requirements.txt`
- Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health Check Path: `/api/health`

Configurar las variables del archivo `.env.example` en el panel de Render. No subir el archivo `.env`.

## Integración opcional con blockchain

La dependencia de `requirements-chain.txt` y las variables `MONAD_RPC_URL`, `CERT_CONTRACT_ADDRESS` e `ISSUER_PRIVATE_KEY` solo son necesarias si se habilita el registro on-chain de certificados. Usar únicamente una wallet de prueba hasta completar una revisión específica del contrato.
