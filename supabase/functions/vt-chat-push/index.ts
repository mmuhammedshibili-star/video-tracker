import { createClient } from "npm:@supabase/supabase-js@2";
import webpush from "npm:web-push@3.6.7";

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const j = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status, headers: { ...cors, "Content-Type": "application/json" } });

// push the latest chat message of a video to the other people on that video
Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
  const token = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
  const { data: u } = await admin.auth.getUser(token);
  if (!u?.user) return j({ ok: false, error: "Login again" }, 401);
  const body = await req.json().catch(() => ({}));
  const { data: m } = await admin.from("video_messages").select("video_id,sender,sender_name,body")
    .eq("id", String(body.message_id || "")).maybeSingle();
  if (!m || m.sender !== u.user.id) return j({ ok: false, error: "Not allowed" }, 403);
  const { data: v } = await admin.from("videos").select("id,title,doctor_id").eq("id", m.video_id).maybeSingle();
  const { data: team } = await admin.from("video_team").select("user_id,role,is_admin").eq("is_active", true);
  const ids = (team || []).filter((t: any) => t.user_id !== m.sender && (t.is_admin || t.role === "editor" || t.role === "uploader" || t.user_id === v!.doctor_id))
    .map((t: any) => t.user_id);
  const { data: cfg } = await admin.from("push_config").select("*").limit(1).single();
  webpush.setVapidDetails(cfg.subject, cfg.vapid_public, cfg.vapid_private);
  const { data: subs } = await admin.from("push_subs").select("id,endpoint,p256dh,auth").in("user_id", ids);
  let sent = 0;
  await Promise.all((subs || []).map(async (s: any) => {
    try {
      await webpush.sendNotification({ endpoint: s.endpoint, keys: { p256dh: s.p256dh, auth: s.auth } },
        JSON.stringify({ title: `💬 ${v!.title}`, body: `${m.sender_name}: ${m.body.slice(0, 140)}`, tag: `chat-${v!.id}`, url: `./?c=${v!.id}` }),
        { TTL: 86400, urgency: "high" });
      sent++;
    } catch (_) { /* dead subscriptions are cleared by vt-push */ }
  }));
  // housekeeping: screenshots and voice notes of videos uploaded more than 7 days ago are erased
  const cutoff = new Date(Date.now() - 7 * 864e5).toISOString();
  const { data: old } = await admin.from("video_messages").select("id,media_path,videos!inner(stage,posted_at)")
    .not("media_path", "is", null).eq("videos.stage", "done").lt("videos.posted_at", cutoff).limit(100);
  if (old?.length) {
    const { error } = await admin.storage.from("vt-chat").remove(old.map((x: any) => x.media_path));
    if (!error) await admin.from("video_messages").update({ media_path: null }).in("id", old.map((x: any) => x.id));
  }
  return j({ ok: true, sent });
});
