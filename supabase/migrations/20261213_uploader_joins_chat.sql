create or replace function public.vt_can_chat(p_id uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(
    select 1 from public.video_team me join public.videos v on v.id = p_id
    where me.user_id = auth.uid() and me.is_active
      and (me.is_admin or me.role in ('editor','uploader') or (me.role = 'doctor' and v.doctor_id = me.user_id)))
$$;

-- the uploader reads and writes in the chat but does not change video links
create or replace function public.vt_set_link(p_id uuid, p_which text, p_url text) returns void
language plpgsql security definer set search_path = public as $$
declare u text := nullif(trim(p_url), '');
begin
  if not public.vt_can_chat(p_id) or exists (select 1 from public.video_team where user_id = auth.uid() and role = 'uploader' and not is_admin)
    then raise exception 'Not allowed'; end if;
  if u is not null and (u !~ '^https://(drive|docs)\.google\.com/' or length(u) > 600) then raise exception 'Google Drive link only'; end if;
  if p_which = 'raw' then update public.videos set raw_link = u, updated_at = now() where id = p_id;
  elsif p_which = 'review' then update public.videos set review_link = u, updated_at = now() where id = p_id;
  elsif p_which = 'final' then update public.videos set final_link = u, updated_at = now() where id = p_id;
  else raise exception 'Bad link type'; end if;
end $$;
