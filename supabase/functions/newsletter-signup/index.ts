// BC Private College Intelligence — public newsletter signup.
// Powers the form at https://learnlynk.ca/intelligence
//
// Flow: validate -> resolve the subscriber's institution_num from the latest
// `institutions` snapshot (so their brief is personalized to who they overlap
// with) -> upsert into `subscribers` with EXPRESS consent (status='subscribed',
// CASL-clean, unlike the cold-loaded 'implied' list) -> send a welcome email
// (doubles as the consent confirmation) -> return JSON.
//
// Deploy (you have the Supabase access token; I don't):
//   supabase functions deploy newsletter-signup --project-ref gufmxxwoybmuoksgmpnx --no-verify-jwt
// One-time secret (Resend key for the welcome email):
//   supabase secrets set RESEND_API_KEY=<your key> --project-ref gufmxxwoybmuoksgmpnx
//
// SUPABASE_URL + SUPABASE_SERVICE_ROLE_KEY are injected automatically.

import { createClient } from "https://esm.sh/@supabase/supabase-js@2";

const FROM = "BC College Intelligence <news@learnlynk.ca>";
const REPLY_TO = "tushar@learnlynk.ca";
const NOTIFY_TO = "tushar@learnlynk.ca"; // founder gets a heads-up on each new signup

// Escape user input before putting it in any HTML email (defensive; the values
// reach an inbox we read).
const esc = (s: string) =>
  s.replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]!));

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), {
    status,
    headers: { ...cors, "Content-Type": "application/json" },
  });

const nowISO = () => new Date().toISOString();
const isEmail = (s: string) => /^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(s);

async function sendWelcome(email: string, name: string) {
  const key = Deno.env.get("RESEND_API_KEY");
  if (!key) return; // welcome email is best-effort; never block the signup
  const hi = name ? `Hi ${esc(name)},` : "Hi there,";
  const html = `<!doctype html><html><body style="margin:0;background:#E8ECF1;font-family:'Inter',-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;">
  <div style="max-width:480px;margin:0 auto;padding:40px 16px;">
    <div style="background:#fff;border:1px solid #E2E8F0;border-radius:14px;overflow:hidden;">
      <div style="height:5px;background:#0369A1;"></div>
      <div style="padding:34px 32px;">
        <div style="width:46px;height:46px;line-height:46px;text-align:center;background:#0369A1;border-radius:10px;color:#fff;font-weight:800;font-size:20px;">BC</div>
        <div style="font-size:12px;font-weight:700;color:#64748B;letter-spacing:.04em;margin-top:13px;">BC PRIVATE COLLEGE INTELLIGENCE</div>
        <h1 style="font-size:22px;font-weight:800;color:#0F172A;margin:16px 0 10px;">You're in.</h1>
        <p style="font-size:15px;line-height:23px;color:#475569;margin:0 0 14px;">${hi}</p>
        <p style="font-size:15px;line-height:23px;color:#475569;margin:0 0 14px;">You'll now get the BC Private College Intelligence brief every two weeks — every competitor move in your corner of the BC market: new programs and campuses, fee changes, compliance penalties, and the industry news that touches your segment. Filtered to the schools you actually overlap with.</p>
        <p style="font-size:15px;line-height:23px;color:#475569;margin:0;">Your first brief is on its way. Just reply to this email if you ever want to tell us which competitors matter most to you — a real person (me) reads every reply.</p>
        <p style="font-size:15px;line-height:23px;color:#0F172A;font-weight:700;margin:18px 0 0;">— Tushar, LearnLynk</p>
        <div style="border-top:1px solid #E2E8F0;margin-top:24px;padding-top:16px;font-size:12px;line-height:18px;color:#94A3B8;">Brought to you by <a href="https://learnlynk.ca" style="color:#0369A1;font-weight:700;text-decoration:none;">LearnLynk</a> — the operations platform built for BC private colleges. You signed up at learnlynk.ca/intelligence; every brief has a one-click unsubscribe.</div>
      </div>
    </div>
  </div></body></html>`;
  try {
    await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        from: FROM,
        to: [email],
        reply_to: REPLY_TO,
        subject: "You're subscribed — BC Private College Intelligence",
        html,
      }),
    });
  } catch (_) { /* best-effort */ }
}

async function notifyOwner(email: string, name: string, college: string, matched: boolean) {
  const key = Deno.env.get("RESEND_API_KEY");
  if (!key) return; // best-effort; never block the signup
  const html = `<div style="font-family:-apple-system,'Segoe UI',Helvetica,Arial,sans-serif;font-size:14px;color:#0F172A;">
    <p><b>New BC Intelligence subscriber</b></p>
    <ul>
      <li><b>Email:</b> ${esc(email)}</li>
      <li><b>Name:</b> ${esc(name) || "(none given)"}</li>
      <li><b>College:</b> ${esc(college) || "(none given)"}</li>
      <li><b>Matched to registry:</b> ${matched ? "yes" : "no — needs mapping before they get a brief"}</li>
    </ul>
    <p style="color:#64748B;">Reply to this email to reach them directly.</p>
  </div>`;
  try {
    await fetch("https://api.resend.com/emails", {
      method: "POST",
      headers: { Authorization: `Bearer ${key}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        from: FROM,
        to: [NOTIFY_TO],
        reply_to: email, // hit reply to respond straight to the new subscriber
        subject: `New brief subscriber: ${college || email}`,
        html,
      }),
    });
  } catch (_) { /* best-effort */ }
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return json({ error: "Method not allowed" }, 405);

  let body: Record<string, unknown>;
  try { body = await req.json(); } catch { return json({ error: "Invalid request." }, 400); }

  const email = String(body.email ?? "").trim().toLowerCase();
  const college = String(body.college ?? "").trim();
  const institutionNumInput = String(body.institution_num ?? "").trim();
  const name = String(body.name ?? "").trim().slice(0, 120);
  const consent = body.consent === true;

  // Honeypot: the form has a hidden `website` field real users never see/fill;
  // bots fill every field. Pretend success so bots don't learn they were caught.
  if (String(body.website ?? "").trim()) return json({ ok: true });

  if (!isEmail(email)) return json({ error: "Please enter a valid email." }, 400);
  if (!college && !institutionNumInput) return json({ error: "Please select your college." }, 400);
  if (!consent) return json({ error: "Consent is required to subscribe." }, 400);

  const supabase = createClient(
    Deno.env.get("SUPABASE_URL")!,
    Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!,
  );

  // Prefer the exact institution_num the searchable dropdown selected; fall back to a
  // fuzzy name match for plain-text submissions. Unmatched -> 'PENDING' (NOT NULL
  // satisfied; won't generate a brief until mapped, so it can't pollute the pipeline).
  let institutionNum = "PENDING";
  try {
    const base = supabase.from("institutions").select("institution_num,name,snapshot_date");
    const { data } = institutionNumInput
      ? await base.eq("institution_num", institutionNumInput).limit(1)
      : await base.ilike("name", `%${college}%`).order("snapshot_date", { ascending: false }).limit(1);
    if (data && data.length && data[0].institution_num) institutionNum = data[0].institution_num as string;
  } catch (_) { /* fall back to PENDING */ }

  // Don't resurrect someone who explicitly unsubscribed — let them know to use the
  // email link instead of silently re-adding them.
  const { data: existing } = await supabase
    .from("subscribers").select("status").eq("email", email).maybeSingle();
  if (existing && existing.status === "unsubscribed") {
    return json({ error: "This address previously unsubscribed. Reply to any past brief to re-subscribe." }, 409);
  }

  const ts = nowISO();
  const row: Record<string, unknown> = {
    email,
    institution_num: institutionNum,
    contact_name: name || null,
    status: "subscribed",
    updated_at: ts,
  };
  if (!existing) row.created_at = ts;

  const { error } = await supabase.from("subscribers").upsert(row, { onConflict: "email" });
  if (error) return json({ error: "Could not save your signup. Please try again." }, 500);

  // Welcome + owner notification only on a genuinely new or converting signup —
  // never on repeat POSTs of an already-subscribed address. Caps any abuse to one
  // welcome/notification per address.
  if (!existing || existing.status !== "subscribed") {
    const matched = institutionNum !== "PENDING";
    await sendWelcome(email, name);
    await notifyOwner(email, name, college, matched);
  }
  return json({ ok: true, matched: institutionNum !== "PENDING" });
});
