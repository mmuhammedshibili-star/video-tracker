-- Owner can correct a video's type or doctor after adding it
create or replace function public.vt_set_kind_doctor(p_id uuid, p_kind text, p_doctor uuid) returns void
language plpgsql security definer set search_path = public as $$
declare v public.videos; k text := case when p_kind = 'reel' then 'reel' else 'video' end;
begin
  if not public.vt_is_owner() then raise exception 'Not allowed'; end if;
  select * into v from public.videos where id = p_id for update;
  if v.id is null then raise exception 'Not allowed'; end if;
  if not exists (select 1 from public.video_team where user_id = p_doctor and role = 'doctor' and is_active) then raise exception 'Doctor not found'; end if;
  if k <> v.kind then
    if v.stage in ('ready','done') then raise exception 'Not allowed'; end if;
    update public.videos set kind = k,
      t_yt_thumb = (k = 'reel' or v.direct), t_fb_thumb = (k = 'reel' or v.direct),
      t_seo = (k = 'reel' or v.direct), t_fb_video = (k = 'reel' or v.direct) where id = p_id;
  end if;
  update public.videos set doctor_id = p_doctor, updated_at = now() where id = p_id;
  insert into public.video_events(video_id, actor, action) values (p_id, auth.uid(), 'edited');
end $$;
revoke execute on function public.vt_set_kind_doctor(uuid,text,uuid) from public, anon;
grant execute on function public.vt_set_kind_doctor(uuid,text,uuid) to authenticated;
