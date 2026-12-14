-- Which Drive files may be removed: videos uploaded 3+ days ago, and previews replaced by a newer one.
create or replace function public.vt_file_base(p_name text) returns text language sql immutable set search_path = public as $$
  select lower(trim(regexp_replace(regexp_replace(p_name, '\.[A-Za-z0-9]{2,4}$', ''), '(_(PREVIEW|FINAL|music|no_music|v[0-9]+))+$', '', 'i')))
$$;

create or replace function public.vt_drive_due() returns jsonb language sql stable security definer set search_path = public as $$
  with linked as (
    select v.id as vid, v.kind, (v.stage = 'done' and v.posted_at < now() - interval '3 days') as expired, f.id, f.folder, f.created_at
    from videos v join drive_files f on f.url in (v.raw_link, v.review_link, v.final_link)
  ), bases as (
    select distinct l.vid, l.kind, l.expired, vt_file_base(f.name) as base from linked l join drive_files f on f.id = l.id
  ), keep as (
    select base from bases where expired is not true
  ), owned as (
    select b.vid, b.kind, f.id, f.folder from bases b join drive_files f
      on f.id in (select id from linked where vid = b.vid)
      or (f.folder in ('review','final') and vt_file_base(f.name) = b.base)
    where b.expired and b.base not in (select base from keep)
  ), expired as (
    select distinct o.id,
      case when o.folder = 'final' then o.id
           when o.folder <> 'review' and o.kind = 'video' then (select x.id from owned x where x.vid = o.vid and x.folder = 'final' limit 1)
      end as saved,
      (o.folder not in ('review','final') and o.kind = 'video') as needs_saved
    from owned o
  ), replaced as (
    select distinct f.id, null::text as saved, false as needs_saved
    from videos v
    join drive_files r on r.url = v.review_link and r.folder = 'review'
    join drive_files f on f.folder = 'review' and f.id <> r.id and f.created_at < r.created_at and vt_file_base(f.name) = vt_file_base(r.name)
    where not exists (select 1 from videos w where f.url in (w.raw_link, w.review_link, w.final_link))
  ), due as (
    select id, saved, needs_saved from expired where not (needs_saved and saved is null)
    union select id, saved, needs_saved from replaced
  )
  select coalesce(jsonb_agg(jsonb_build_object('id', id, 'saved', saved)), '[]'::jsonb) from due
$$;
revoke all on function public.vt_drive_due() from public, anon, authenticated;
grant execute on function public.vt_drive_due() to service_role;

-- Drive space, reported by the script
create table public.drive_status (one boolean primary key default true check (one), used bigint, quota bigint, at timestamptz not null default now());
alter table public.drive_status enable row level security;

-- link finished videos uploaded to "3 Final" to their video
create or replace function public.vt_drive_link_final() returns integer language plpgsql security definer set search_path = public as $$
declare f record; vid uuid; n integer := 0;
begin
  for f in select * from drive_files d where d.folder = 'final' and not exists (select 1 from videos where final_link = d.url) order by d.created_at loop
    select case when count(*) = 1 then (array_agg(v.id))[1] end into vid from videos v
      where v.stage <> 'done' and v.final_link is null
        and (lower(trim(v.title)) = vt_file_base(f.name)
          or (v.video_no ~ '^[0-9]+$' and vt_file_base(f.name) ~ ('^#?' || v.video_no || '([ ._-]|$)'))
          or exists (select 1 from drive_files r where r.url in (v.raw_link, v.review_link) and vt_file_base(r.name) = vt_file_base(f.name)));
    continue when vid is null;
    update videos set final_link = f.url, updated_at = now() where id = vid;
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.vt_drive_link_final() from public, anon, authenticated;
grant execute on function public.vt_drive_link_final() to service_role;
