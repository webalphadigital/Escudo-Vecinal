-- Institutional authorization is managed by Alpha Digital, not by user-editable auth metadata.
create table if not exists public.municipality_admins (
  id bigserial primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  municipality text not null check (length(trim(municipality)) > 0),
  active boolean not null default true,
  granted_at timestamptz not null default now(),
  granted_by text
);

create unique index if not exists municipality_admins_one_active_assignment
  on public.municipality_admins(user_id) where active = true;

create index if not exists municipality_admins_active_lookup
  on public.municipality_admins(user_id, active);

alter table public.municipality_admins enable row level security;
revoke all on public.municipality_admins from anon, authenticated;
grant all on public.municipality_admins to service_role;

create or replace function public.enforce_municipality_admin_limit()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  if new.active then
    perform pg_advisory_xact_lock(hashtext(lower(trim(new.municipality))));
    if (
      select count(*)
      from public.municipality_admins
      where active = true
        and lower(trim(municipality)) = lower(trim(new.municipality))
        and (tg_op = 'INSERT' or id <> new.id)
    ) >= 5 then
      raise exception 'A municipality can have at most five active administrators';
    end if;
  end if;
  return new;
end;
$$;

drop trigger if exists municipality_admin_limit on public.municipality_admins;
create trigger municipality_admin_limit
before insert or update of municipality, active on public.municipality_admins
for each row execute function public.enforce_municipality_admin_limit();

comment on table public.municipality_admins is
  'Institutional access grants managed by Alpha Digital. Never populate from auth.users user_metadata.';


-- Verified community membership is separate from user-editable registration metadata.
create table if not exists public.municipality_memberships (
  id bigserial primary key,
  user_id uuid not null references auth.users(id) on delete cascade,
  municipality text not null check (length(trim(municipality)) > 0),
  active boolean not null default true,
  verified_at timestamptz not null default now(),
  verified_by text
);

create unique index if not exists municipality_memberships_one_active_assignment
  on public.municipality_memberships(user_id) where active = true;
create index if not exists municipality_memberships_active_lookup
  on public.municipality_memberships(user_id, active);

alter table public.municipality_memberships enable row level security;
revoke all on public.municipality_memberships from anon, authenticated;
grant all on public.municipality_memberships to service_role;
comment on table public.municipality_memberships is
  'Community-to-municipality attribution explicitly verified by Alpha Digital; never populated from auth metadata.';
