-- Escudo Vecinal: esquema inicial. Ejecutar en Supabase > SQL Editor.

create table if not exists profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  name text,
  municipality text,
  created_at timestamptz default now()
);

-- Crea el perfil automáticamente al registrarse (usa los datos enviados en sign_up)
create or replace function public.handle_new_user() returns trigger
language plpgsql security definer set search_path = public as $$
begin
  insert into profiles (id, name, municipality)
  values (new.id, new.raw_user_meta_data->>'name', new.raw_user_meta_data->>'municipality')
  on conflict (id) do nothing;
  return new;
end $$;
drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created after insert on auth.users
  for each row execute function public.handle_new_user();

create table if not exists modules (
  id text primary key,
  position int not null,
  title text not null,
  icon text not null default '📘',
  sponsor text not null default '',
  tips jsonb not null default '[]',
  ref text not null default ''
);

create table if not exists module_progress (
  user_id uuid references auth.users(id) on delete cascade,
  module_id text references modules(id) on delete cascade,
  completed_at timestamptz default now(),
  primary key (user_id, module_id)
);

create table if not exists simulations (
  id text primary key,
  position int not null,
  sender text not null,
  message text not null,
  options jsonb not null,
  correct_option int not null,
  feedback_ok text not null,
  feedback_bad text not null
);

-- Estadística anónima: sin id de usuario y sin el texto de los mensajes
create table if not exists simulation_answers (
  id bigserial primary key,
  simulation_id text,
  correct boolean not null,
  municipality text,
  created_at timestamptz default now()
);

create table if not exists analysis_events (
  id bigserial primary key,
  category text not null,
  risk text not null,
  channel text,
  municipality text,
  created_at timestamptz default now()
);

create table if not exists certificates (
  id uuid primary key default gen_random_uuid(),
  user_id uuid unique references auth.users(id) on delete cascade,
  name text not null,
  code text unique not null,
  cert_hash text not null,
  tx_hash text,
  issued_at timestamptz default now()
);

create table if not exists sponsors (
  id bigserial primary key,
  name text not null,
  type text not null,
  module_id text references modules(id) on delete set null
);

-- Vistas agregadas para el panel municipal
create or replace view v_module_completion as
  select m.id, m.title, m.position, count(p.user_id)::int as completed
  from modules m left join module_progress p on p.module_id = m.id group by m.id;
create or replace view v_scam_types as
  select category, count(*)::int as total from analysis_events group by category;
create or replace view v_zone_topics as
  select municipality, category, count(*)::int as total
  from analysis_events where municipality is not null group by municipality, category;

-- Seguridad: todo cerrado para el público; el backend usa la service role (que la ignora)
alter table profiles enable row level security;
alter table modules enable row level security;
alter table module_progress enable row level security;
alter table simulations enable row level security;
alter table simulation_answers enable row level security;
alter table analysis_events enable row level security;
alter table certificates enable row level security;
alter table sponsors enable row level security;
revoke all on v_module_completion, v_scam_types, v_zone_topics from anon, authenticated;

-- Contenido inicial (editable): 4 módulos y 3 simulaciones
insert into modules (id, position, title, icon, tips, ref) values
('banco', 1, 'Fraudes bancarios', '🏦',
 '["Un banco nunca te pide token, clave ni códigos por mensaje o llamada.","Ante un supuesto error de transferencia, no devuelvas plata: consultá en el banco.","Cómo reconocer un falso empleado bancario: apura, amenaza y pide datos."]',
 'Verificá entrando directamente al sitio o app oficial de tu banco.'),
('wapp', 2, 'Estafas por WhatsApp y SMS', '💬',
 '["Desconfiá de enlaces de recarga, premios o ''su línea será suspendida''.","Activá la verificación en dos pasos de WhatsApp.","Cuidado con el SIM swap: si tu línea se queda sin señal sin motivo, avisá a tu empresa."]',
 'Consultá a tu empresa de telefonía por sus canales oficiales.'),
('compras', 3, 'Compras seguras en Marketplace', '🛒',
 '["Desconfiá de precios demasiado bajos y de quien pide seña por adelantado.","Concretá la compra en un lugar público y revisá el producto.","Validá que el dinero esté acreditado en tu cuenta, no solo el comprobante."]',
 'Dónde denunciar en Jujuy: comisaría, fiscalía o línea 137.'),
('acoso', 4, 'Ciberacoso y cuentas falsas', '🧑‍🎓',
 '["Guardá capturas y fechas como prueba antes de bloquear.","Una cuenta nueva sin historial que te escribe mucho puede ser falsa.","Hablá con un adulto o docente de confianza; no estás solo/a."]',
 'En casos graves, denunciá ante las autoridades.')
on conflict (id) do nothing;

insert into simulations (id, position, sender, message, options, correct_option, feedback_ok, feedback_bad) values
('sim1', 1, '“Banco” · número desconocido',
 'Detectamos un movimiento sospechoso en su cuenta. Verifique ahora en bit.ly/seg-banco-24 o se bloqueará en 1 hora.',
 '["Entro al link para verificar","Ignoro el mensaje y abro la app oficial del banco","Respondo con mi token para validar"]', 1,
 'Es una estafa clásica: presión de tiempo y un link acortado. Verificá siempre desde el canal oficial.',
 'Un banco no pide token ni manda links para “verificar”. Entrá solo desde la app o el sitio oficial.'),
('sim2', 2, 'Mamá (número nuevo)',
 'Hola hijo, me cambié de celular y se me bloqueó el home banking. ¿Me hacés una transferencia urgente? Después te explico.',
 '["Transfiero rápido, es mi mamá","La llamo al número de siempre para confirmar","Le pido el CBU y transfiero la mitad"]', 1,
 'Ante un “familiar con número nuevo”, confirmá por llamada a su número conocido antes de mandar plata.',
 'Puede ser alguien que se hace pasar por tu familiar. Primero llamá al número de siempre.'),
('sim3', 3, 'Telecom · SMS',
 'Su línea será suspendida. Recargue y reclame 10 GB gratis en recarga-premios.net',
 '["Hago clic para reclamar los 10 GB","Borro el SMS y consulto en la app oficial de mi telecom","Lo reenvío a mis contactos"]', 1,
 'Los enlaces falsos de recarga buscan tus datos. Consultá en los canales oficiales de tu empresa.',
 'Ese enlace puede robar tus datos. Borralo y consultá en la app oficial.')
on conflict (id) do nothing;

-- Auspiciantes: cargar los reales cuando existan, por ejemplo:
-- insert into sponsors (name, type, module_id) values ('Nombre del banco', 'Patrocinio de contenido', 'banco');
-- update modules set sponsor = 'Con apoyo de Nombre del banco' where id = 'banco';
