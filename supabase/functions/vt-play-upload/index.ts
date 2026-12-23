// Laptop uploads a small 720p play copy of a preview/final. Auth: shared key kept in table vt_play_key (service role only).
// x-action: cleanup -> removes play copies of videos posted (stage done) 3+ days ago.
import { createClient } from "jsr:@supabase/supabase-js@2";
const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const reply = (s: number, b: unknown) => new Response(JSON.stringify(b), { status: s, headers: { "Content-Type": "application/json" } });
const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
Deno.serve(async (req: Request) => {
  if (req.method !== "POST") return reply(405, { error: "POST only" });
  const key = req.headers.get("x-key") ?? "";
  const { data: k } = await sb.from("vt_play_key").select("key").eq("one", true).maybeSingle();
  if (!k || !key || key !== k.key) return reply(403, { error: "bad key" });
  if (req.headers.get("x-action") === "cleanup") {
    const cut = new Date(Date.now() - 3 * 864e5).toISOString();
    const { data } = await sb.from("videos").select("id,play_path").eq("stage", "done").not("play_path", "is", null).lt("updated_at", cut).limit(200);
    const rows = data ?? [];
    if (rows.length) {
      await sb.storage.from("vt-play").remove(rows.map((r) => r.play_path as string));
      await sb.from("videos").update({ play_path: null }).in("id", rows.map((r) => r.id));
    }
    return reply(200, { ok: true, removed: rows.length });
  }
  if (req.headers.get("x-action") === "media") {
    // lists the photos / voice notes of one video's chat with 1-hour download links (for the editing tasks)
    const vid = req.headers.get("x-video-id") ?? "";
    if (!UUID.test(vid)) return reply(400, { error: "bad video id" });
    const { data: ms } = await sb.from("video_messages").select("id,created_at,sender_name,body,media_path,media_type").eq("video_id", vid).not("media_path", "is", null).order("created_at");
    const out = [];
    for (const m of ms ?? []) {
      const { data: u } = await sb.storage.from("vt-chat").createSignedUrl(m.media_path as string, 3600);
      out.push({ id: m.id, created_at: m.created_at, sender: m.sender_name, type: m.media_type, caption: m.body, ext: (m.media_path as string).split(".").pop(), url: u?.signedUrl ?? null });
    }
    return reply(200, { ok: true, media: out });
  }
  const id = req.headers.get("x-video-id") ?? "";
  if (!UUID.test(id)) return reply(400, { error: "bad video id" });
  const { data: v } = await sb.from("videos").select("id,play_path,play_ver").eq("id", id).maybeSingle();
  if (!v) return reply(404, { error: "no such video" });
  const buf = new Uint8Array(await req.arrayBuffer());
  if (buf.length < 1000 || buf.length > 95_000_000) return reply(413, { error: "size " + buf.length });
  const path = `${id}/${Date.now()}.mp4`;
  const up = await sb.storage.from("vt-play").upload(path, buf, { contentType: "video/mp4", cacheControl: "31536000" });
  if (up.error) return reply(500, { error: up.error.message });
  const { error } = await sb.from("videos").update({ play_path: path, play_at: new Date().toISOString(), play_ver: (v.play_ver ?? 0) + 1 }).eq("id", id);
  if (error) { await sb.storage.from("vt-play").remove([path]); return reply(500, { error: error.message }); }
  if (v.play_path && v.play_path !== path) await sb.storage.from("vt-play").remove([v.play_path]);
  return reply(200, { ok: true, path, bytes: buf.length });
});
