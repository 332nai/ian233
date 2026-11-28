// 悉尼吃喝 专业版: Supabase Edge Function "pro"
// Deploy: Edge Functions > Deploy a new function > Via Editor, name it "pro", paste this file,
// then turn OFF "Enforce JWT verification" for it (it checks the user's login itself).
// Secret (Edge Functions > Secrets): STRIPE_SECRET_KEY, a Stripe restricted key with
//   Checkout Sessions: Read, Subscriptions: Read, Customer portal: Write.
// SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are provided by Supabase.
//
// Every call carries the signed in user's access token in the x-user-token header.
// POST {op:"status"}             {pro, status, until}; refreshes from Stripe when the period has ended
// POST {op:"claim", session_id}  after Stripe Checkout: link the subscription to this account
// POST {op:"portal"}             a Stripe customer portal link to change or cancel the subscription

const STRIPE = Deno.env.get("STRIPE_SECRET_KEY") ?? "";
const STRIPE_URL = Deno.env.get("STRIPE_URL") ?? "https://api.stripe.com/v1/";
const SB_URL = Deno.env.get("SUPABASE_URL") ?? "https://hmipkgllqnyvabcntipb.supabase.co";
const SB_SVC = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY") ?? "";
const SB_PUB = "sb_publishable_9tEEaEglzcirAP7ZRu3DCQ_Weczqod8";
const ORIGINS = ["https://ian233.com", "https://www.ian233.com", "http://localhost:8765"];
const RETURN = "https://ian233.com/eat/pro/";

type Sub = { user_id: string; email: string | null; customer_id: string | null; sub_id: string | null; status: string | null; period_end: string | null };

async function stripe(path: string, form?: Record<string, string>) {
  const r = await fetch(STRIPE_URL + path, {
    method: form ? "POST" : "GET",
    headers: { authorization: "Bearer " + STRIPE, ...(form ? { "content-type": "application/x-www-form-urlencoded" } : {}) },
    body: form ? new URLSearchParams(form) : undefined,
  });
  const j = await r.json();
  if (!r.ok) throw new Error("stripe " + r.status + " " + (j?.error?.message ?? ""));
  return j;
}
const sbh = () => ({ apikey: SB_SVC, authorization: "Bearer " + SB_SVC, "content-type": "application/json" });
async function getSub(uid: string): Promise<Sub | undefined> {
  const r = await fetch(`${SB_URL}/rest/v1/subs?user_id=eq.${uid}&select=*`, { headers: sbh() });
  if (!r.ok) throw new Error("db " + r.status);
  return (await r.json())[0];
}
async function putSub(row: Partial<Sub>) {
  const r = await fetch(`${SB_URL}/rest/v1/subs?on_conflict=user_id`, { method: "POST", headers: { ...sbh(), prefer: "resolution=merge-duplicates" }, body: JSON.stringify({ ...row, updated_at: new Date().toISOString() }) });
  if (!r.ok) throw new Error("db " + r.status + " " + (await r.text()).slice(0, 200));
}
async function user(req: Request) {
  const jwt = (req.headers.get("x-user-token") ?? "").trim();
  if (!jwt) return null;
  const r = await fetch(`${SB_URL}/auth/v1/user`, { headers: { apikey: SB_PUB, authorization: "Bearer " + jwt } });
  return r.ok ? await r.json() as { id: string; email?: string } : null;
}
// newer Stripe API versions keep the period end on the subscription items
function periodEnd(s: any): string | null {
  const t = s?.current_period_end ?? s?.items?.data?.[0]?.current_period_end;
  return t ? new Date(t * 1000).toISOString() : null;
}
const active = (s?: Sub) => !!s && (s.status === "active" || s.status === "trialing") && !!s.period_end && Date.parse(s.period_end) > Date.now();
const view = (s?: Sub) => ({ pro: active(s), status: s?.status ?? null, until: s?.period_end ?? null });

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
  let b: { op?: string; session_id?: string };
  try { b = await req.json(); } catch { return out({ error: "bad_json" }, 400); }
  try {
    const u = await user(req);
    if (!u) return out({ error: "login" }, 401);

    if (b.op === "status") {
      let s = await getSub(u.id);
      // the period has ended (renewed or cancelled): ask Stripe once and store the answer
      if (s?.sub_id && STRIPE && (!s.period_end || Date.parse(s.period_end) < Date.now())) {
        const x = await stripe(`subscriptions/${encodeURIComponent(s.sub_id)}`);
        s = { ...s, status: x.status, period_end: periodEnd(x) };
        await putSub(s);
      }
      return out(view(s));
    }

    if (b.op === "claim") {
      const sid = String(b.session_id ?? "").trim();
      if (!/^cs_[A-Za-z0-9_]+$/.test(sid)) return out({ error: "session" });
      if (!STRIPE) return out({ error: "no_stripe" }, 503);
      const cs = await stripe(`checkout/sessions/${encodeURIComponent(sid)}?expand[]=subscription`);
      if (cs.client_reference_id !== u.id) return out({ error: "other_user" }); // the payment link carries the account id
      if (cs.mode !== "subscription" || !cs.subscription) return out({ error: "session" });
      if (cs.status !== "complete") return out({ error: "unpaid" });
      const x = typeof cs.subscription === "string" ? await stripe(`subscriptions/${encodeURIComponent(cs.subscription)}`) : cs.subscription;
      const s: Sub = { user_id: u.id, email: u.email ?? cs.customer_details?.email ?? null, customer_id: typeof cs.customer === "string" ? cs.customer : cs.customer?.id ?? null, sub_id: x.id, status: x.status, period_end: periodEnd(x) };
      await putSub(s);
      return out(view(s));
    }

    if (b.op === "portal") {
      const s = await getSub(u.id);
      if (!s?.customer_id) return out({ error: "no_sub" });
      const p = await stripe("billing_portal/sessions", { customer: s.customer_id, return_url: RETURN });
      return out({ url: p.url });
    }

    return out({ error: "op" }, 400);
  } catch (e) {
    console.error(e);
    return out({ error: "failed" }, 502);
  }
}

if (import.meta.main) Deno.serve(handle);
