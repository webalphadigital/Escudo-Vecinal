-- Exact aggregate queries execute in PostgreSQL, not in a paginated client response.
create or replace function public.municipality_metrics(
  p_municipality text,
  p_from timestamptz default null,
  p_to timestamptz default null
) returns jsonb
language sql
stable
security definer
set search_path = public
as $$
  with answer_rows as (
    select count(*)::bigint as total,
           count(*) filter (where correct)::bigint as correct
    from public.simulation_answers
    where municipality = p_municipality
      and (p_from is null or created_at >= p_from)
      and (p_to is null or created_at < p_to)
  ),
  event_rows as (
    select category, count(*)::bigint as total
    from public.analysis_events
    where municipality = p_municipality
      and (p_from is null or created_at >= p_from)
      and (p_to is null or created_at < p_to)
    group by category
  ),
  module_rows as (
    select m.id as module_id, m.title, count(distinct mm.user_id)::bigint as completed
    from public.modules m
    join public.module_progress mp on mp.module_id = m.id
    join public.municipality_memberships mm
      on mm.user_id = mp.user_id
     and mm.municipality = p_municipality
     and mm.active = true
    where (p_from is null or mp.completed_at >= p_from)
      and (p_to is null or mp.completed_at < p_to)
    group by m.id, m.title, m.position
    order by m.position
  )
  select jsonb_build_object(
    'simulations', (select total from answer_rows),
    'correct', (select correct from answer_rows),
    'verifications', coalesce((select sum(total) from event_rows), 0),
    'categories', coalesce((select jsonb_agg(jsonb_build_object('name', category, 'count', total)) from event_rows), '[]'::jsonb),
    'modules', coalesce((select jsonb_agg(jsonb_build_object('id', module_id, 'title', title, 'completed', completed)) from module_rows), '[]'::jsonb)
  );
$$;

revoke all on function public.municipality_metrics(text, timestamptz, timestamptz) from public, anon, authenticated;
grant execute on function public.municipality_metrics(text, timestamptz, timestamptz) to service_role;
