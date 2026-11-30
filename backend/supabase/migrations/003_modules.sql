-- Additive and idempotent module catalogue expansion.
insert into public.modules (id, position, title, icon, sponsor, tips, ref) values
('billeteras_qr', 5, 'Billeteras digitales y pagos QR', '📲', '', '["Verificá el nombre del comercio y el importe antes de confirmar.","No compartas claves, PIN ni códigos de validación.","Ante un problema, abrí la billetera desde su aplicación oficial."]'::jsonb, 'Consultá la ayuda dentro de la aplicación oficial de tu billetera.'),
('identidad_digital', 6, 'Protección de la identidad digital', '🪪', '', '["No envíes fotos de documentos ni selfies a contactos no verificados.","Activá doble factor en tus cuentas importantes.","Si sospechás una suplantación, contactá a la plataforma por su canal oficial."]'::jsonb, 'Verificá solicitudes de identidad en los canales oficiales de cada servicio.'),
('correos_fraudulentos', 7, 'Correos electrónicos fraudulentos', '✉️', '', '["Revisá con atención el dominio completo del remitente.","No abras adjuntos inesperados ni ingreses claves desde enlaces del correo.","Entrá al servicio escribiendo su dirección oficial en el navegador."]'::jsonb, 'Accedé al servicio desde su sitio o aplicación oficial.'),
('ofertas_laborales_falsas', 8, 'Ofertas laborales falsas', '💼', '', '["Desconfiá de ofertas que exigen pagos para postularte o ingresar.","Verificá la empresa y la vacante en sus canales oficiales.","No compartas documentos ni datos bancarios antes de validar la propuesta."]'::jsonb, 'Contactá a la empresa mediante sus canales oficiales publicados.'),
('enlaces_sospechosos', 9, 'Enlaces sospechosos', '🔗', '', '["Comprobá el dominio completo antes de abrir un enlace.","Desconfiá de direcciones con errores, guiones extraños o extensiones inesperadas.","No ingreses datos desde enlaces recibidos por mensajes no solicitados."]'::jsonb, 'Escribí manualmente la dirección del sitio oficial.')
on conflict (id) do nothing;

update public.modules
set ref = 'Para consultas o reclamos, utilizá los canales oficiales publicados por la plataforma o entidad correspondiente.'
where id = 'compras';
