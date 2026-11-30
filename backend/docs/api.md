# Contrato de la API (Escudo Vecinal)

Base: `/api`. Errores: `{ "message": "..." }`. 401 = sesión inválida; 403 = cuenta sin verificar o sin permiso. Rutas protegidas reciben `Authorization: Bearer <token>`.

## Auth
- `POST /auth/register` `{name,email,password,municipality}` → respuesta neutra constante. No revela si el email ya existe.
- `POST /auth/login` `{email,password}` → `{token,user:{id,name,email,municipality,verified}}`
- `POST /auth/logout` → `{ok:true}`
- `GET /auth/me` → `{user:{id,email,verified,name,municipality}}`
- `POST /auth/resend-verification` y `POST /auth/forgot-password` → respuestas neutras.

## Verificador
- `POST /analyze` `{text,channel}` → `{risk,title,signals,advice,action}`.
- El mensaje original se analiza localmente mediante reglas y no se envía al proveedor de IA. La IA, si está configurada, recibe únicamente canal, categoría, riesgo y señales genéricas. No se almacena texto del mensaje.

## Módulos
- `GET /modules` → `[{id,title,icon,sponsor,tips,ref,completed}]`
- `GET /modules/:id` → mismo objeto.
- `POST /modules/:id/complete` → `{ok:true,completed:true}`.
- El catálogo y la elegibilidad del certificado se calculan dinámicamente sobre todos los módulos activos; no hay un total fijo en código.

## Simulaciones
- `GET /simulations` → `[{id,from,message,options}]` (no expone la respuesta correcta).
- `POST /simulations/:id/answer` `{option:int}` → `{correct,correct_option,feedback}`.

## Certificados de participación
- `GET /certificate` → estado de emisión y elegibilidad.
- `POST /certificate` `{name}` → emite un certificado de participación al completar todos los módulos. No es una acreditación oficial. En producción se bloquea la emisión si `CERT_SALT=dev-salt`.
- `GET /certificate/verify/{code}` es público y limitado por IP: `{valid,type,issued_at,name}`. El nombre se abrevia como primer nombre e inicial del último apellido; no devuelve datos de cuenta. Tipo: `participación`.

## Municipio
- `GET /municipality/metrics?from=ISO_DATETIME&to=ISO_DATETIME` requiere sesión verificada y habilitación institucional activa.
- Los conteos exactos se calculan en PostgreSQL mediante la RPC `municipality_metrics`, no en páginas de resultados del cliente.
- Devuelve `simulations`, `detection_rate`, `verifications`, `scam_types` y `modules` únicamente cuando cada grupo alcanza `K_MIN`. Los datos de módulos provienen de `municipality_memberships` activos y progreso agregado.
- Si se envían ambos límites de período, puede incluir `comparison` frente al período anterior de igual duración. Cada métrica comparada aparece solo si ambos períodos superan `K_MIN`.
- Cada consulta se registra en `access_audit` con user_id, municipio, endpoint y fecha; nunca IP ni contenido de consulta. Roles institucionales: `admin` y `viewer`.

## Configuración de red
- `TRUSTED_PROXY_HOPS` define cuántos proxies confiables agregan direcciones al final de `X-Forwarded-For` (predeterminado: 1). Ajustar al número real de proxies del entorno. Con 0 se ignora la cabecera.

## Pendientes conocidos
- El frontend invoca `GET /campaigns/resolve`, pero ese endpoint no está implementado. Queda documentado como pendiente; no se agrega en este cambio.
- Las migraciones SQL 003, 004 y 005 se preparan en el repositorio, pero deben revisarse y aplicarse manualmente en un entorno controlado. No se ejecutaron.

## Validación local
Desde `backend/apps/api`: `pip install -r requirements-dev.txt`, `pytest -q` y `pip-audit -r requirements.txt`. Estos comandos deben ejecutarse en el entorno del proyecto antes de aprobar el cambio.
