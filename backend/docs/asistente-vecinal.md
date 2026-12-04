# Asistente Vecinal — diseño y operación

## Alcance inicial

Asistente Vecinal se integra en la SPA activa del frontend, servida desde `index.html`, con contexto ciudadano e institucional. No se utilizan las antiguas páginas `vecinos.html` ni `municipios.html`. En esta primera versión responde consultas generales de prevención; no consulta cuentas, expedientes, identidades ni datos privados de municipios.

## Arquitectura

1. El widget web se entrega por separado en el frontend actualizado; este cambio incorpora únicamente la API.
2. El widget llama a `POST /api/chatbot/message` en la API FastAPI existente.
3. El backend aplica respuestas preventivas curadas por reglas para temas frecuentes.
4. Si no hay coincidencia, puede usar Anthropic con `ANTHROPIC_API_KEY` y `CHATBOT_AI_MODEL`, sin cambiar el modelo del verificador.
5. Si la IA no está configurada o falla, devuelve una orientación segura que invita a reformular la consulta.

## Privacidad y seguridad

- No se guardan mensajes, prompts ni historial del chatbot en base de datos.
- El historial del widget existe solo en memoria del navegador y se pierde al recargar.
- Las consultas que requieren IA se envían al proveedor configurado. La interfaz lo informa antes de enviar.
- Antes de cualquier clasificación o envío a IA, el backend bloquea consultas que coincidan con patrones detectables de email, DNI, CBU/CVU, alias etiquetado, teléfono o números de tarjeta. La detección es preventiva y no garantiza identificar todos los datos sensibles.
- No enviar contraseñas, códigos OTP, tokens, datos bancarios ni información personal.
- El endpoint limita la entrada a 1.200 caracteres y aplica 12 solicitudes por minuto por IP.
- El límite por IP es local a una instancia del backend; si se escala a varias instancias, migrar el rate limit a un mecanismo compartido.
- Las respuestas son orientativas y no sustituyen a bancos ni autoridades.
- No se ejecutan acciones ni se accede a datos privados desde el chat.

## Configuración

No se agrega una nueva clave obligatoria. Se reutiliza `ANTHROPIC_API_KEY`; el chatbot tiene una variable independiente `CHATBOT_AI_MODEL`, cuyo valor predeterminado es `claude-haiku-5-5`. Así el chatbot no cambia el modelo del verificador existente (`AI_MODEL`). Sin clave de IA, funcionan las respuestas curadas y el fallback.

## Costos estimativos de IA

Los temas cubiertos por reglas no generan llamadas al proveedor. Solo el fallback consume tokens. Como referencia ilustrativa, para una interacción de 800 tokens de entrada y 180 de salida (tarifas publicadas por Anthropic para prompts de hasta 100K tokens):

- Claude Sonnet 5.5 (USD 2/MTok entrada, USD 10/MTok salida): aproximadamente USD 0,0034 por respuesta; USD 3,40 cada 1.000 respuestas de IA.
- Claude Haiku 5.5 (modelo predeterminado del chatbot; USD 0,10/MTok entrada, USD 0,50/MTok salida): aproximadamente USD 0,00017 por respuesta; USD 0,17 cada 1.000 respuestas de IA.

Son cálculos orientativos, no una cotización ni un presupuesto garantizado. El consumo real depende del tamaño del prompt, la respuesta, el modelo configurado y los precios vigentes. Configurar un límite de gasto en la cuenta del proveedor antes de habilitarlo para público general.

## Validación pendiente antes de producción

- Ejecutar `pytest` desde `backend/apps/api`.
- Probar consultas curadas, fallback con IA y fallback sin clave.
- Probar el widget del frontend actualizado en contexto ciudadano e institucional, móvil y escritorio.
- Confirmar límite de gasto y política de retención del proveedor.
- Desplegar backend y frontend coordinadamente; el preview del frontend no basta mientras Render no tenga el endpoint nuevo.
