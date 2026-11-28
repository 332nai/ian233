// 悉尼吃喝 Pro: Supabase Edge Function "pro"
// Deploy: Edge Functions > Deploy a new function > Via Editor, name it "pro", paste this file,
// then turn OFF "Enforce JWT verification" for it.
// Secrets (Edge Functions > Secrets):
//   STRIPE_SECRET_KEY   a Stripe restricted key with read access to Checkout Sessions
//   GH_DATA_TOKEN       a GitHub fine-grained token with read access to the contents of 332nai/eat-data
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase.
//
// POST {op:"claim", session_id}   after paying: check the Stripe checkout session, return the unlock code
// POST {op:"data", code, dev, v?} full list for a valid code (at most 3 devices per code); {same:true} if v is current
// POST {op:"owner"} + admin login   the site owner's own code (created once)
// POST {op:"full"} + service role   full list for the other functions (ask, place)
// POST {op:"is", code}             {pro:true|false}, used by ask

const STRIPE = Deno.env.get("STRIPE_SECRET_KEY") ?? "";
const GH = Deno.env.get("GH_DATA_TOKEN") ?? "";
const GH_URL = Deno.env.get("GH_DATA_URL") ?? "https://api.github.com/repos/332nai/eat-data/contents/full.json";
const SB_URL = Deno.env.get("SUPABASE_URL") ?? "https://hmipkgllqnyvabcntipb.supabase.co";
const SB_SVC = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? "";
const SB_PUB = "sb_publishable_9tEEaEglzcirAP7ZRu3DCQ_Weczqod8";
const PRICE = Number(Deno.env.get("PRO_PRICE_CENTS") ?? 199); // A$1.99
const CURRENCY = Deno.env.get("PRO_CURRENCY") ?? "aud";
const MAX_DEV = Number(Deno.env.get("PRO_MAX_DEVICES") ?? 3);
const ORIGINS = ["https://ian233.com", "https://www.ian233.com", "http://localhost:8765"];

// ---------- full list from the private repo, cached ----------
let FULL: unknown[] = [], ver = "", fullAt = 0;
async function full() {
  if (FULL.length && Date.now() - fullAt < 10 * 60_000) return FULL;
  const r = await fetch(GH_URL, { headers: { authorization: "Bearer " + GH, accept: "application/vnd.github.raw+json", "user-agent": "ian233-eat" } });
  if (!r.ok) { if (FULL.length) return FULL; throw new Error("github " + r.status); }
  const text = await r.text();
  FULL = JSON.parse(text); fullAt = Date.now();
  const h = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  ver = Array.from(new Uint8Array(h)).slice(0, 8).map((x) => x.toString(16).padStart(2, "0")).join("");
  return FULL;
}

// ---------- table helpers (service role) ----------
const sbh = () => ({ apikey: SB_SVC, authorization: "Bearer " + SB_SVC, "content-type": "application/json" });
async function sel(path: string) { const r = await fetch(`${SB_URL}/rest/v1/${path}`, { headers: sbh() }); if (!r.ok) throw new Error("db " + r.status + " " + (await r.text()).slice(0, 200)); return await r.json(); }
async function ins(table: string, row: unknown, upsert = false) {
  const r = await fetch(`${SB_URL}/rest/v1/${table}`, { method: "POST", headers: { ...sbh(), prefer: upsert ? "resolution=merge-duplicates,return=representation" : "return=representation" }, body: JSON.stringify(row) });
  if (!r.ok) throw new Error("db " + r.status + " " + (await r.text()).slice(0, 200));
  return await r.json();
}
async function patch(path: string, row: unknown) { await fetch(`${SB_URL}/rest/v1/${path}`, { method: "PATCH", headers: sbh(), body: JSON.stringify(row) }); }

const ALPHA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"; // no 0/O, 1/I/L
function newCode() { const b = crypto.getRandomValues(new Uint8Array(8)); const c = [...b].map((x) => ALPHA[x % ALPHA.length]).join(""); return `EAT-${c.slice(0, 4)}-${c.slice(4)}`; }
const clean = (c: unknown) => String(c ?? "").trim().toUpperCase().replace(/\s+/g, "").slice(0, 20);

async function codeRow(code: string) {
  const a = await sel(`pro_codes?code=eq.${encodeURIComponent(code)}&select=code,revoked,note`);
  return a[0] as { code: string; revoked: boolean; note: string | null } | undefined;
}
// a code works on up to MAX_DEV devices; a device already on the list always works
async function device(code: string, dev: string) {
  dev = String(dev ?? "").slice(0, 64);
  if (!dev) return false;
  const a = await sel(`pro_devices?code=eq.${encodeURIComponent(code)}&select=dev`);
  if (a.some((x: { dev: string }) => x.dev === dev)) { await patch(`pro_devices?code=eq.${encodeURIComponent(code)}&dev=eq.${encodeURIComponent(dev)}`, { last_at: new Date().toISOString() }); return true; }
  if (a.length >= MAX_DEV) return false;
  await ins("pro_devices", { code, dev });
  return true;
}
async function adminUser(req: Request) {
  const jwt = (req.headers.get("x-user-token") ?? "").trim();
  if (!jwt) return null;
  const r = await fetch(`${SB_URL}/auth/v1/user`, { headers: { apikey: SB_PUB, authorization: "Bearer " + jwt } });
  if (!r.ok) return null;
  const u = await r.json();
  const a = await sel(`admins?uid=eq.${u.id}&select=uid`);
  return a.length ? u : null;
}

function cors(origin: string | null) {
  const o = origin && ORIGINS.includes(origin) ? origin : ORIGINS[0];
  return { "access-control-allow-origin": o, "access-control-allow-headers": "authorization, x-client-info, apikey, content-type, x-user-token", "access-control-allow-methods": "POST, OPTIONS", vary: "origin" };
}
export async function handle(req: Request): Promise<Response> {
  const origin = req.headers.get("origin");
  const h = { ...cors(origin), "content-type": "application/json; charset=utf-8" };
  if (req.method === "OPTIONS") return new Response("ok", { headers: h });
  const out = (o: unknown, status = 200) => new Response(JSON.stringify(o), { status, headers: h });
  if (req.method !== "POST") return out({ error: "method" }, 405);
  if (origin && !ORIGINS.includes(origin)) return out({ error: "origin" }, 403);
  let b: { op?: string; code?: string; dev?: string; v?: string; session_id?: string };
  try { b = await req.json(); } catch { return out({ error: "bad_json" }, 400); }
  try {
    if (b.op === "full") {
      if (!SB_SVC || req.headers.get("authorization") !== "Bearer " + SB_SVC) return out({ error: "auth" }, 401);
      const rows = await full();
      return out({ v: ver, rows });
    }

    if (b.op === "is") {
      const c = await codeRow(clean(b.code));
      return out({ pro: !!c && !c.revoked });
    }

    if (b.op === "data") {
      const code = clean(b.code);
      const c = code ? await codeRow(code) : undefined;
      if (!c) return out({ error: "invalid" });
      if (c.revoked) return out({ error: "revoked" });
      if (c.note !== "owner" && !(await device(code, b.dev ?? ""))) return out({ error: "devices" });
      const rows = await full();
      if (b.v && b.v === ver) return out({ same: true, v: ver });
      return out({ v: ver, rows });
    }

    if (b.op === "claim") {
      const sid = String(b.session_id ?? "").trim();
      if (!/^cs_[A-Za-z0-9_]+$/.test(sid)) return out({ error: "session" });
      const had = await sel(`pro_codes?session_id=eq.${encodeURIComponent(sid)}&select=code`);
      if (had.length) return out({ code: had[0].code });
      if (!STRIPE) return out({ error: "no_stripe" }, 503);
      const r = await fetch(`${Deno.env.get("STRIPE_URL") ?? "https://api.stripe.com/v1/"}checkout/sessions/${encodeURIComponent(sid)}`, { headers: { authorization: "Bearer " + STRIPE } });
      if (!r.ok) return out({ error: "session" });
      const s = await r.json();
      if (s.payment_status !== "paid") return out({ error: "unpaid" });
      if (String(s.currency).toLowerCase() !== CURRENCY || Number(s.amount_total) < PRICE) return out({ error: "amount" });
      const code = newCode();
      try { await ins("pro_codes", { code, session_id: sid, email: s.customer_details?.email ?? null }); }
      catch { const again = await sel(`pro_codes?session_id=eq.${encodeURIComponent(sid)}&select=code`); if (again.length) return out({ code: again[0].code }); throw new Error("save"); }
      return out({ code });
    }

    if (b.op === "owner") {
      const u = await adminUser(req);
      if (!u) return out({ error: "auth" }, 401);
      const had = await sel(`pro_codes?note=eq.owner&revoked=eq.false&select=code&limit=1`);
      if (had.length) return out({ code: had[0].code });
      const code = newCode();
      await ins("pro_codes", { code, note: "owner", email: u.email ?? null });
      return out({ code });
    }

    return out({ error: "op" }, 400);
  } catch (e) {
    console.error(e);
    return out({ error: "failed" }, 502);
  }
}

if (import.meta.main) Deno.serve(handle);
