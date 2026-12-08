# Eve Builder Challenge — ficha de entrega

## Proyecto

**Nombre:** Escudo Vecinal — Asistente Vecinal con Eve

**Repositorio público:** https://github.com/webalphadigital/Escudo-Vecinal

**Rama de desarrollo:** https://github.com/webalphadigital/Escudo-Vecinal/tree/feat/escudo-vecinal-eve-agents

**Descripción para el formulario (menos de 100 caracteres):**

Escudo Vecinal: an AI civic assistant detecting scams and guiding citizens to municipal services.

## Problema real

Los vecinos reciben mensajes falsos sobre subsidios, bancos, premios y trámites. A menudo no saben distinguir una comunicación legítima de una estafa ni dónde consultar información municipal verificada.

## Solución propuesta

Un Asistente Vecinal coordinado por Eve que deriva mensajes sospechosos al analizador antifraude existente y responde consultas municipales solo con fuentes institucionales permitidas. Si no puede verificar una afirmación, lo dice claramente.

## Uso de Eve

Eve será el runtime/coordinador del agente: instrucciones persistentes, herramientas tipadas y, si las pruebas lo justifican, subagentes especializados. El frontend y los servicios actuales permanecen separados.

## Estado de entrega

- [x] Repositorio público.
- [x] Rama independiente creada.
- [x] Documento de arquitectura añadido.
- [x] Matriz de evaluaciones definida.
- [ ] Eve inicializado y dependencias instaladas.
- [ ] Herramienta conectada al endpoint antifraude real y contrato confirmado.
- [ ] Fuentes municipales oficiales configuradas.
- [ ] Evaluaciones ejecutadas y resultados registrados.
- [ ] Demo funcional grabada y publicada.
- [ ] Seguir a @eve en X.
- [ ] Publicar post público mencionando @eve y “Builder Challenge”.
- [ ] Completar formulario de envío.

## Publicación sugerida para X

I'm building Escudo Vecinal for the @eve Builder Challenge!

An AI-powered civic assistant that helps neighbors identify digital scams and find verified municipal information.

Built to make trusted digital guidance more accessible in local communities.

#EveBuilderChallenge

https://github.com/webalphadigital/Escudo-Vecinal

## Guion de demo (60–90 segundos)

1. Presentar Escudo Vecinal y el problema de los mensajes falsos.
2. Pegar un mensaje sintético que promete un beneficio y solicita datos bancarios.
3. Mostrar cómo el coordinador deriva al analizador antifraude real y explica sus señales.
4. Preguntar por un trámite municipal y mostrar una respuesta con fuente oficial.
5. Preguntar por un beneficio no verificado y mostrar que el agente no inventa información.
6. Cerrar mostrando el repositorio y la arquitectura Eve.

**Importante:** no presentar la demo como funcional hasta haber ejecutado las pruebas y conectado las herramientas reales. No usar datos personales ni credenciales reales en la grabación.
