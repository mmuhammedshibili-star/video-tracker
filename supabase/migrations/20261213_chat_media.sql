-- Screenshots and voice notes in the video chat (private bucket, 1 MB per file)
alter table public.video_messages
  add column if not exists media_path text,
  add column if not exists media_type text check (media_type in ('image','audio'));

insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('vt-chat','vt-chat', false, 1048576, array['image/jpeg','audio/webm','audio/mp4','audio/ogg'])
on conflict (id) do nothing;

create or replace function public.vt_can_chat_path(p_name text) returns boolean
language plpgsql stable security definer set search_path = public as $$
begin
  if p_name !~ '^[0-9a-f-]{36}/[0-9a-f-]{36}\.(jpg|webm|m4a|ogg)$' then return false; end if;
  return public.vt_can_chat(split_part(p_name, '/', 1)::uuid);
end $$;
revoke execute on function public.vt_can_chat_path(text) from public, anon;
grant execute on function public.vt_can_chat_path(text) to authenticated;

create policy vt_chat_read on storage.objects for select to authenticated using (bucket_id = 'vt-chat' and public.vt_can_chat_path(name));
create policy vt_chat_insert on storage.objects for insert to authenticated with check (bucket_id = 'vt-chat' and public.vt_can_chat_path(name));
create policy vt_chat_delete on storage.objects for delete to authenticated
  using (bucket_id = 'vt-chat' and public.vt_can_chat_path(name) and (owner_id = auth.uid()::text or public.vt_is_owner()));

create or replace function public.vt_send_media(p_id uuid, p_path text, p_type text, p_body text) returns uuid
language plpgsql security definer set search_path = public as $$
declare mid uuid;
begin
  if p_type not in ('image','audio') or split_part(p_path,'/',1) <> p_id::text or not public.vt_can_chat_path(p_path)
    then raise exception 'Not allowed'; end if;
  mid := public.vt_send_message(p_id, p_body);
  update public.video_messages set media_path = p_path, media_type = p_type where id = mid;
  return mid;
end $$;
revoke execute on function public.vt_send_media(uuid,text,text,text) from public, anon;
grant execute on function public.vt_send_media(uuid,text,text,text) to authenticated;
