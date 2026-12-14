-- Files seen in the Drive folders, pushed by a small Apps Script, and linked to videos.
create table public.drive_files (
  id text primary key, folder text not null, name text not null, url text not null,
  created_at timestamptz not null default now());
alter table public.drive_files enable row level security;
create policy drive_files_team on public.drive_files for select to authenticated
  using (exists (select 1 from public.video_team m where m.user_id = auth.uid() and m.is_active));

-- hash of the key the script made for itself (first caller registers it); no client access
create table public.drive_sync_key (one boolean primary key default true check (one), hash text not null);
alter table public.drive_sync_key enable row level security;

create or replace function public.vt_drive_sync(p_key text, p_files jsonb) returns integer
language plpgsql security definer set search_path = public as $$
declare h text := encode(sha256(convert_to(coalesce(p_key,''), 'UTF8')), 'hex');
  f record; base text; vid uuid; n integer := 0; is_raw boolean;
begin
  if length(coalesce(p_key,'')) < 30 then raise exception 'Not allowed'; end if;
  insert into drive_sync_key(hash) values (h) on conflict (one) do nothing;
  if not exists (select 1 from drive_sync_key where hash = h) then raise exception 'Not allowed'; end if;

  delete from drive_files where id not in (select x->>'id' from jsonb_array_elements(p_files) x);
  insert into drive_files(id, folder, name, url, created_at)
    select x->>'id', x->>'folder', left(x->>'name', 300), x->>'url', (x->>'created')::timestamptz
    from jsonb_array_elements(p_files) x
    where x->>'url' ~ '^https://(drive|docs)\.google\.com/' and length(x->>'url') <= 600
  on conflict (id) do update set folder = excluded.folder, name = excluded.name, url = excluded.url;

  for f in select * from drive_files where folder <> 'final' order by created_at loop
    is_raw := f.folder <> 'review';
    continue when exists (select 1 from videos where raw_link = f.url or review_link = f.url);
    base := lower(trim(regexp_replace(regexp_replace(f.name, '\.[A-Za-z0-9]{2,4}$', ''), '(_PREVIEW|_music|_no_music)$', '', 'i')));
    select case when count(*) = 1 then (array_agg(v.id))[1] end into vid
      from videos v join video_team t on t.user_id = v.doctor_id
      where v.stage <> 'done'
        and case when is_raw then v.raw_link is null else v.review_link is null end
        and (f.folder not like 'shibili%' or t.display_name ilike '%shibili%')
        and (f.folder not like 'sahla%' or t.display_name ilike '%sahla%')
        and (f.folder not like '%\_long' or v.kind = 'video')
        and (f.folder not like '%\_reel' or v.kind = 'reel')
        and (lower(trim(v.title)) = base
          or (v.video_no ~ '^[0-9]+$' and base ~ ('^#?' || v.video_no || '([ ._-]|$)')));
    continue when vid is null;
    if is_raw then update videos set raw_link = f.url, updated_at = now() where id = vid;
    else update videos set review_link = f.url, updated_at = now(),
        stage_at = case when stage in ('new','editing') then now() else stage_at end,
        stage = case when stage in ('new','editing') then 'discussion' else stage end
      where id = vid;
    end if;
    n := n + 1;
  end loop;
  return n;
end $$;
revoke all on function public.vt_drive_sync(text, jsonb) from public, anon, authenticated;
grant execute on function public.vt_drive_sync(text, jsonb) to service_role;
