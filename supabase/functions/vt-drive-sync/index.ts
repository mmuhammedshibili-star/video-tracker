// Called by the Drive Apps Script. No user session: the script's own key is checked inside vt_drive_sync.
import { createClient } from "jsr:@supabase/supabase-js@2";

const sb = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!);
const reply = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") return reply(405, { error: "POST only" });
  const text = await req.text();
  if (text.length > 500_000) return reply(413, { error: "too big" });
  let body: { key?: string; files?: unknown; used?: unknown; quota?: unknown };
  try { body = JSON.parse(text); } catch { return reply(400, { error: "bad json" }); }
  if (typeof body.key !== "string" || !Array.isArray(body.files)) return reply(400, { error: "bad request" });
  const { data, error } = await sb.rpc("vt_drive_sync", { p_key: body.key, p_files: body.files });
  if (error) return reply(403, { error: error.message });
  // vt_drive_sync accepted the key, so the rest is safe to run
  const fin = await sb.rpc("vt_drive_link_final");
  if (typeof body.used === "number" && typeof body.quota === "number") {
    await sb.from("drive_status").upsert({ one: true, used: body.used, quota: body.quota, at: new Date().toISOString() });
  }
  const due = await sb.rpc("vt_drive_due");
  return reply(200, { linked: (data ?? 0) + (fin.data ?? 0), remove: due.data ?? [] });
});
