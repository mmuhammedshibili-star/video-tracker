import { createClient } from "npm:@supabase/supabase-js@2";

const CORS = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, apikey, content-type, x-client-info",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Content-Type": "application/json",
};
const DOMAIN = "team.misriyya.healthcare";
const ROLES = ["doctor", "editor", "uploader"];
const j = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: CORS });

function checkNew(username: string, name: string, role: string, password: string): string | null {
  if (!/^[a-z0-9._-]{3,30}$/.test(username)) return "Username: 3-30 letters/numbers, no spaces";
  if (!name) return "Name required";
  if (!ROLES.includes(role)) return "Bad role";
  if (password.length < 6) return "Password must be at least 6 characters";
  return null;
}

Deno.serve(async (req: Request) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: CORS });
  try {
    const admin = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
    const body = await req.json().catch(() => ({}));
    const action = body.action;

    const createMember = async (username: string, name: string, role: string, password: string, isAdmin: boolean, sort: number) => {
      const { data: exists } = await admin.from("video_team").select("user_id").eq("username", username).maybeSingle();
      if (exists) return "Username already taken";
      const { data: cu, error: ce } = await admin.auth.admin.createUser({
        email: `${username}@${DOMAIN}`, password, email_confirm: true, user_metadata: { display_name: name },
      });
      if (ce || !cu?.user) return ce?.message || "Could not create";
      const { error: ie } = await admin.from("video_team").insert({ user_id: cu.user.id, username, display_name: name, role, is_admin: isAdmin, sort_order: sort });
      if (ie) { await admin.auth.admin.deleteUser(cu.user.id); return ie.message; }
      return null;
    };

    if (action === "setup") {
      const { count } = await admin.from("video_team").select("user_id", { count: "exact", head: true });
      if ((count || 0) > 0) return j({ ok: false, error: "Setup already done" }, 403);
      const username = String(body.username || "").trim().toLowerCase();
      const name = String(body.display_name || "").trim();
      const password = String(body.password || "");
      const bad = checkNew(username, name, "doctor", password);
      if (bad) return j({ ok: false, error: bad }, 400);
      const err = await createMember(username, name, "doctor", password, true, 1);
      return err ? j({ ok: false, error: err }, 400) : j({ ok: true });
    }

    const token = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
    const { data: u, error: ue } = await admin.auth.getUser(token);
    if (ue || !u?.user) return j({ ok: false, error: "Login again" }, 401);
    const { data: me } = await admin.from("video_team").select("*").eq("user_id", u.user.id).eq("is_active", true).maybeSingle();
    if (!me?.is_admin) return j({ ok: false, error: "Only admin can manage the team" }, 403);

    if (action === "create") {
      const username = String(body.username || "").trim().toLowerCase();
      const name = String(body.display_name || "").trim();
      const role = String(body.role || "");
      const password = String(body.password || "");
      const bad = checkNew(username, name, role, password);
      if (bad) return j({ ok: false, error: bad }, 400);
      const err = await createMember(username, name, role, password, false, Number(body.sort_order) || 100);
      return err ? j({ ok: false, error: err }, 400) : j({ ok: true });
    }

    const target = String(body.user_id || "");
    const { data: t } = await admin.from("video_team").select("*").eq("user_id", target).maybeSingle();
    if (!t || t.removed_at) return j({ ok: false, error: "Member not found" }, 404);

    if (action === "password") {
      const password = String(body.password || "");
      if (password.length < 6) return j({ ok: false, error: "Password must be at least 6 characters" }, 400);
      if (t.user_id !== me.user_id && t.is_admin) return j({ ok: false, error: "Not allowed" }, 403);
      const { error } = await admin.auth.admin.updateUserById(target, { password });
      if (error) return j({ ok: false, error: error.message }, 400);
      return j({ ok: true });
    }
    // "delete": the login is destroyed and the person leaves the list; the row stays so old videos keep their names
    if (action === "delete") {
      if (t.user_id === me.user_id || t.is_admin) return j({ ok: false, error: "An admin cannot be deleted" }, 400);
      const gone = `rm-${String(t.user_id).replace(/-/g, "").slice(0, 20)}`;
      const { error } = await admin.auth.admin.updateUserById(target, {
        email: `${gone}@${DOMAIN}`, email_confirm: true, password: crypto.randomUUID() + crypto.randomUUID(), ban_duration: "876000h",
      });
      if (error) return j({ ok: false, error: error.message }, 400);
      const { error: ue2 } = await admin.from("video_team").update({ is_active: false, removed_at: new Date().toISOString(), username: gone }).eq("user_id", target);
      if (ue2) return j({ ok: false, error: ue2.message }, 500);
      await admin.from("push_subs").delete().eq("user_id", target);
      return j({ ok: true });
    }
    if (action === "update") {
      const patch: Record<string, unknown> = {};
      if (body.display_name) patch.display_name = String(body.display_name).trim();
      if (body.role && ROLES.includes(body.role) && t.user_id !== me.user_id) patch.role = body.role;
      if (body.sort_order !== undefined && body.sort_order !== null && body.sort_order !== "") patch.sort_order = Number(body.sort_order) || 100;
      if (body.is_active !== undefined) {
        if (t.user_id === me.user_id) return j({ ok: false, error: "You cannot deactivate yourself" }, 400);
        patch.is_active = !!body.is_active;
      }
      if (patch.role && patch.role !== t.role && t.role === "doctor") {
        const { count } = await admin.from("videos").select("id", { count: "exact", head: true }).eq("doctor_id", t.user_id);
        if ((count || 0) > 0) return j({ ok: false, error: "This doctor already has videos, so the role cannot change" }, 400);
      }
      const { error } = await admin.from("video_team").update(patch).eq("user_id", target);
      if (error) return j({ ok: false, error: error.message }, 400);
      return j({ ok: true });
    }
    return j({ ok: false, error: "Unknown action" }, 400);
  } catch (e) {
    return j({ ok: false, error: String((e as Error)?.message || e) }, 500);
  }
});
