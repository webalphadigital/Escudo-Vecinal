# Backend Escudo Vecinal (FastAPI + Supabase + Resend)

## 1. Supabase
1. Creá un proyecto en supabase.com.
2. SQL Editor: pegá y ejecutá `supabase/migrations/001_init.sql`.
3. Authentication > Providers > Email: activá **Confirm email**.
4. Authentication > URL Configuration: agregá `https://escudo-vecinal-pi.vercel.app/` (y `https://escudo-vecinal-git-main-fabian-36be.vercel.app/`) en Redirect URLs.
5. Project Settings > API: copiá `URL`, `anon key` y `service_role key` a tu `.env` (la service role nunca va al frontend).

## 2. Resend (emails)
- Verificación: Supabase > Authentication > SMTP Settings > Enable custom SMTP con
  host `smtp.resend.com`, puerto `465`, usuario `resend`, contraseña = tu API key de Resend,
  y un remitente de tu dominio verificado en Resend.
- Bienvenida: el backend usa `RESEND_API_KEY` y `RESEND_FROM`. Sin dominio verificado, Resend solo entrega a tu propio email.

## 3. Correr local
```bash
cd apps/api
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # completar valores
uvicorn app.main:app --reload --port 8000
```
Docs interactivas: http://localhost:8000/docs · Salud: http://localhost:8000/api/health

## 4. Probar
```bash
pytest tests            # pip install pytest
curl -X POST localhost:8000/api/analyze -H 'Content-Type: application/json' \
  -d '{"text":"Soy del banco, pasame el código","channel":"whatsapp"}'
```
Para ver métricas en una demo con pocos datos, poné `K_MIN=1`.

## 5. Monad testnet (opcional)
`pip install -r requirements-chain.txt` y completá `MONAD_RPC_URL`, `CERT_CONTRACT_ADDRESS`, `ISSUER_PRIVATE_KEY`.
`services/chain.py` asume una función `registerCertificate(bytes32)`; ajustala al contrato real. Usá una wallet de testnet solo para esto.

## 6. Desplegar
Cualquier servicio con Python (Render, Railway, Fly). Comando: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`.
Cargá las variables de `.env.example` en el panel del servicio y poné la URL del frontend en `CORS_ORIGINS`.

## Reglas de privacidad
Nunca se guarda ni se loguea el texto de los mensajes. Solo se guardan categoría, riesgo, canal y municipio. Las claves van solo en variables de entorno.
