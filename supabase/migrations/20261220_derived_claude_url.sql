-- Reels / FB videos cut from a long video start with the long video's Claude chat link
create or replace function public.vt_derived_claude_url() returns trigger
language plpgsql security definer set search_path to 'public' as $$
declare n text;
begin
  if new.claude_url is null and new.source = 'system' then
    n := substring(new.note from '^Long video #(\d+)');
    if n is not null then
      select v.claude_url into new.claude_url from videos v
        where v.video_no = n and v.kind = 'video' and v.doctor_id = new.doctor_id limit 1;
    end if;
  end if;
  return new;
end $$;
revoke all on function public.vt_derived_claude_url() from public, anon, authenticated;

create or replace trigger vt_derived_claude_url before insert on public.videos for each row execute function vt_derived_claude_url();
