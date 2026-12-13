-- Only the video's doctor or the owner may confirm; the editor no longer can.
do $$
declare def text := pg_get_functiondef('public.vt_set_stage(uuid,text)'::regprocedure);
begin
  if position(',(''discussion'',''confirmed''))' in def) = 0 then raise exception 'vt_set_stage changed; review by hand'; end if;
  execute replace(def, ',(''discussion'',''confirmed''))', ')');
end $$;
