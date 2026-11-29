# Contrato de la API (Escudo Vecinal)

Base: `/api`. Errores siempre como `{ "message": "..." }`. 401 = sesión inválida, 403 = cuenta sin verificar o sin permiso.
Rutas con sesión: enviar `Authorization: Bearer <token>`.

## Auth
- `POST /auth/register` `{name,email,password,municipality}` → `{ok,message,user:{id,name,email,verified:false}}`
- `POST /auth/login` `{email,password}` → `{token,user:{id,name,email,municipality,verified}}` (403 si no verificó)
- `POST /auth/logout` → `{ok:true}`
- `GET /auth/me` → `{user:{id,email,verified,name,municipality}}`
- `POST /auth/resend-verification` `{email}` → `{ok,message}`
- `POST /auth/forgot-password` `{email}` → `{ok,message}`
- `POST /auth/reset-password` `{token,password}` → `{ok,message}`

## Verificador
- `POST /analyze` `{text,channel}` (channel: whatsapp|sms|email|llamada|otro) →
  `{risk:"alto|medio|bajo",title,signals:[...],advice,action}`
  action: `bloquear_y_denunciar | verificar_canal_oficial | ante_la_duda_verificar`

## Módulos (sesión opcional: con sesión trae `completed`)
- `GET /modules` → `[{id,title,icon,sponsor,tips:[...],ref,completed}]`
- `GET /modules/:id` → mismo objeto
- `POST /modules/:id/complete` (sesión verificada) → `{ok:true,completed:true}`

## Simulaciones
- `GET /simulations` → `[{id,from,message,options:[...]}]` (sin la respuesta correcta)
- `POST /simulations/:id/answer` `{option:int}` → `{correct,correct_option,feedback}`

## Certificado (sesión verificada)
- `GET /certificate` → `{issued:false,eligible:bool}` o `{issued:true,eligible:false,name,code,tx_hash,explorer_url}`
- `POST /certificate` `{name}` → `{ok:true,issued:true,name,code,tx_hash,explorer_url}` (403 si faltan módulos, 409 si ya emitido)

## Municipio
- `GET /municipality/metrics` (requiere sesión verificada y habilitación institucional activa) devuelve un objeto con `municipality` y, cuando alcanzan el umbral `K_MIN`, `simulations`, `detection_rate` y `verifications`. También puede incluir `sponsors` y `scam_types` agregados por categoría.
  No devuelve `neighbors`, `certified`, `modules` ni `zones` en la implementación actual. Los grupos por debajo de `K_MIN` se omiten.
