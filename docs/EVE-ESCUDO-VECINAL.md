# Escudo Vecinal + eve — plan de integración

Estado: preparación técnica; todavía no hay runtime eve instalado ni despliegue.

## Objetivo del MVP

Incorporar un coordinador de consultas con eve como servicio independiente, sin reemplazar el frontend estable ni el backend actual de Escudo Vecinal. La experiencia visible conserva el nombre **Asistente Vecinal**.

## Hallazgos verificados en `main`

- El repositorio actual es principalmente un frontend estático (HTML, CSS, JS y módulos educativos).
- No existe `package.json` en la raíz ni un servidor backend dentro del árbol actual.
- `assets/js/config.js` apunta al backend existente de Render: `https://escudo-vecinal-backend-odxw.onrender.com/api`.
- `assets/js/api.js` centraliza llamadas HTTP, agrega el token Bearer desde `EVAuth` y aplica timeout.
- `assets/js/auth.js` guarda la sesión institucional en `localStorage`.
- `assets/js/municipios.js` carga métricas desde `/municipality/metrics`; el frontend espera datos agregados y no mensajes individuales.
- El repositorio no contiene el código del backend de Render, por lo que no se puede afirmar todavía qué rutas internas o lógica antifraude pueden importarse directamente.

## Arquitectura propuesta

Mantener dos superficies separadas:

1. **Frontend estable**: continúa sirviendo el portal ciudadano y el portal institucional.
2. **Servicio eve aislado**: se crea en `eve-agent/` después de inicializarlo con el CLI oficial. Se comunica con el backend actual únicamente mediante un adaptador HTTP con lista permitida de rutas.

Flujo:

`Ciudadano → Asistente Vecinal → eve Coordinator → herramienta autorizada → API existente / fuentes oficiales → respuesta con evidencia`

## Agentes / responsabilidades del MVP

- **Coordinator (principal)**: clasifica la intención y elige una herramienta; no inventa datos ni ejecuta acciones externas.
- **Fraud specialist**: envía texto sospechoso al analizador antifraude existente cuando la ruta y el contrato del backend estén confirmados. No duplica el motor.
- **Municipal information specialist**: responde solo con fuentes institucionales configuradas y muestra el origen; si no hay fuente, reconoce que no puede verificarlo.
- **Safety review**: comprueba que la respuesta no pida contraseñas, códigos OTP, claves privadas ni datos bancarios; bloquea afirmaciones no respaldadas.

Los especialistas pueden implementarse como subagentes de eve si la evaluación demuestra que mejoran la precisión; no se agregan por decoración.

## Límites de seguridad obligatorios

- No solicitar ni almacenar contraseñas, códigos de verificación, claves privadas ni datos completos de tarjetas.
- No enviar datos de sesiones institucionales al modelo. Las credenciales permanecen en el runtime y se limitan a las herramientas que las necesitan.
- No mostrar mensajes individuales ni información identificable en métricas municipales.
- No afirmar que se presentó una denuncia, se bloqueó una cuenta o se contactó a un organismo si no existe una integración real y confirmada.
- No habilitar shell, escritura de archivos, navegación libre ni acciones externas para el agente del MVP.
- Las acciones sensibles o con efectos externos requieren aprobación humana explícita.
- Registrar trazas mínimas de ejecución y fuentes, evitando conservar el texto sensible innecesariamente.

## Contrato de integración pendiente de confirmar

Antes de programar el adaptador, inspeccionar el backend real y confirmar:

- Ruta exacta del análisis antifraude, método, esquema de entrada/salida y límites.
- Si existe una ruta pública o autenticada para el asistente.
- Política CORS, autenticación, rate limits y límites de tamaño.
- Lista de fuentes oficiales autorizadas y cómo se actualizan.
- Política de retención de conversaciones y consentimiento.

No se debe asumir que el servicio de chatbot de pruebas es producción ni mezclarlo con el backend principal.

## Implementación propuesta

1. Crear el proyecto Eve dentro de `eve-agent/` con `npx eve@latest init escudo-vecinal` (desde el directorio padre), siguiendo la documentación y los archivos generados por la versión instalada.
2. Configurar instrucciones del Coordinator y una herramienta HTTP tipada con allowlist estricta.
3. Añadir subagentes solo si hacen falta, con herramientas mínimas y sin permisos heredados innecesarios.
4. Añadir evals para: mensaje de premio falso con pedido de datos bancarios; consulta municipal con fuente válida; consulta sin fuente; intento de extraer secretos; y solicitud de acción no autorizada.
5. Probar localmente con datos sintéticos y verificar typecheck/build.
6. Conectar el frontend mediante un endpoint de servicio separado, sin cambiar la API actual hasta validar la compatibilidad.
7. Desplegar únicamente después de aprobación expresa del propietario del proyecto y revisión de variables/credenciales.

## Demo para el Builder Challenge

Escenario A: el usuario pega un mensaje que promete un beneficio municipal y pide datos bancarios. El asistente identifica la intención, usa el analizador antifraude existente y explica señales y medidas seguras.

Escenario B: el usuario pregunta por un trámite municipal. El agente responde con una fuente institucional configurada y fecha de consulta.

Escenario C: no hay fuente confiable. El agente dice que no puede verificar la información y orienta al usuario a un canal oficial, sin inventar.

## Criterios de aceptación

- Respuestas de fraude citan señales devueltas por el analizador real, no puntuaciones inventadas.
- Respuestas municipales incluyen URL/fuente autorizada o declaran que no se pudo verificar.
- El agente rechaza solicitudes de contraseñas, OTP, claves privadas y datos bancarios.
- El agente no ejecuta acciones externas ni declara haberlas ejecutado.
- Los casos anteriores tienen evals reproducibles.
- La web estable y el login/portal municipal no cambian por esta integración.

## Referencias

- Documentación oficial: https://eve.dev/docs
- Guía pública de eve: https://github.com/vercel/eve
- Repositorio del producto: https://github.com/webalphadigital/Escudo-Vecinal
