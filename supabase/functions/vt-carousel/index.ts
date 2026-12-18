// Called by the daily carousel scheduled task (no user session): its own key is checked via vt_carousel_key_ok.
import { createClient } from "jsr:@supabase/supabase-js@2";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const cors = { "Access-Control-Allow-Origin": "*", "Access-Control-Allow-Headers": "content-type, authorization, apikey", "Access-Control-Allow-Methods": "POST, GET, OPTIONS" };
const reply = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json", ...cors } });

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response(null, { headers: cors });
  if (req.method === "GET") return new Response("ok", { headers: { "Content-Type": "text/plain", ...cors } });
  if (req.method !== "POST") return reply(405, { error: "POST only" });
  const text = await req.text();
  if (text.length > 3_000_000) return reply(413, { error: "too big" });
  let b: { key?: string; action?: string; title?: string; id?: string; n?: number; b64?: string };
  try { b = JSON.parse(text); } catch { return reply(400, { error: "bad json" }); }
  const ok = await sb.rpc("vt_carousel_key_ok", { p_key: b.key ?? "" });
  if (ok.error || ok.data !== true) return reply(403, { error: "not allowed" });
  if (b.action === "new") {
    const title = String(b.title ?? "").trim().slice(0, 140);
    if (!title) return reply(400, { error: "title" });
    const r = await sb.from("carousels").insert({ title }).select("id").single();
    if (r.error) return reply(500, { error: r.error.message });
    return reply(200, { id: r.data.id });
  }
  if (b.action === "img") {
    const n = Number(b.n);
    if (!b.id || !Number.isInteger(n) || n < 1 || n > 20 || typeof b.b64 !== "string") return reply(400, { error: "bad request" });
    const row = await sb.from("carousels").select("id,day,images").eq("id", b.id).single();
    if (row.error) return reply(404, { error: "no carousel" });
    const raw = b.b64.replace(/^data:image\/\w+;base64,/, "");
    const bytes = Uint8Array.from(atob(raw), (c) => c.charCodeAt(0));
    const path = `${row.data.day}/${row.data.id}/${n}.jpg`;
    const up = await sb.storage.from("vt-carousel").upload(path, bytes, { contentType: "image/jpeg", upsert: true, cacheControl: "31536000" });
    if (up.error) return reply(500, { error: up.error.message });
    const imgs: string[] = row.data.images ?? [];
    imgs[n - 1] = path;
    const filled = Array.from({ length: imgs.length }, (_, i) => imgs[i] ?? "").filter(Boolean);
    const upd = await sb.from("carousels").update({ images: filled }).eq("id", b.id);
    if (upd.error) return reply(500, { error: upd.error.message });
    return reply(200, { ok: true, count: filled.length });
  }
  return reply(400, { error: "bad action" });
});
