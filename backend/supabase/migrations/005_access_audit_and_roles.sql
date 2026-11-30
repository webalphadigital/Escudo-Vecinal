-- Audit contains only institutional actor ID and route metadata; no IP or payload.
create table if not exists public.access_audit (
  id bigserial primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  municipality text not null,
  endpoint text not null,
  created_at timestamptz not null default now()
);

create index if not exists access_audit_municipality_created_idx
  on public.access_audit (municipality, created_at desc);
create index if not exists access_audit_user_created_idx
  on public.access_audit (user_id, created_at desc);

alter table public.access_audit enable row level security;
revoke all on public.access_audit from public, anon, authenticated;
grant all on public.access_audit to service_role;

alter table public.municipality_admins
  add column if not exists role text not null default 'admin';
alter table public.municipality_admins
  drop constraint if exists municipality_admins_role_check;
alter table public.municipality_admins
  add constraint municipality_admins_role_check check (role in ('admin', 'viewer'));

comment on column public.municipality_admins.role is
  'Institutional access level: admin or viewer. Existing assignments retain admin by default.';
