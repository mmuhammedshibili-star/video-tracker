-- Per-video chat + Drive links (additive only)
alter table public.videos
  add column if not exists raw_link text,
  add column if not exists review_link text,
  add column if not exists final_link text;

create table if not exists public.video_messages (
  id uuid primary key default gen_random_uuid(),
  video_id uuid not null references public.videos(id) on delete cascade,
  sender uuid,
  sender_name text not null,
  body text not null check (length(body) between 1 and 2000),
  created_at timestamptz not null default now()
);
create index if not exists video_messages_video_idx on public.video_messages(video_id, created_at);

create or replace function public.vt_can_chat(p_id uuid) returns boolean
language sql stable security definer set search_path = public as $$
  select exists(
    select 1 from public.video_team me join public.videos v on v.id = p_id
    where me.user_id = auth.uid() and me.is_active
      and (me.is_admin or me.role = 'editor' or (me.role = 'doctor' and v.doctor_id = me.user_id)))
$$;

alter table public.video_messages enable row level security;
drop policy if exists vt_messages_read on public.video_messages;
create policy vt_messages_read on public.video_messages for select to authenticated using (public.vt_can_chat(video_id));
revoke all on public.video_messages from anon, authenticated;
grant select on public.video_messages to authenticated;

create or replace function public.vt_send_message(p_id uuid, p_body text) returns uuid
language plpgsql security definer set search_path = public as $$
declare me public.video_team; mid uuid;
begin
  select * into me from public.video_team where user_id = auth.uid() and is_active;
  if me.user_id is null or not public.vt_can_chat(p_id) then raise exception 'Not allowed'; end if;
  insert into public.video_messages(video_id, sender, sender_name, body)
    values (p_id, me.user_id, me.display_name, left(trim(p_body), 2000)) returning id into mid;
  update public.videos set updated_at = now() where id = p_id;
  return mid;
end $$;

create or replace function public.vt_set_link(p_id uuid, p_which text, p_url text) returns void
language plpgsql security definer set search_path = public as $$
declare u text := nullif(trim(p_url), '');
begin
  if not public.vt_can_chat(p_id) then raise exception 'Not allowed'; end if;
  if u is not null and (u !~ '^https://(drive|docs)\.google\.com/' or length(u) > 600) then raise exception 'Google Drive link only'; end if;
  if p_which = 'raw' then update public.videos set raw_link = u, updated_at = now() where id = p_id;
  elsif p_which = 'review' then update public.videos set review_link = u, updated_at = now() where id = p_id;
  elsif p_which = 'final' then update public.videos set final_link = u, updated_at = now() where id = p_id;
  else raise exception 'Bad link type'; end if;
end $$;

revoke execute on function public.vt_can_chat(uuid), public.vt_send_message(uuid,text), public.vt_set_link(uuid,text,text) from public, anon;
grant execute on function public.vt_can_chat(uuid), public.vt_send_message(uuid,text), public.vt_set_link(uuid,text,text) to authenticated;
