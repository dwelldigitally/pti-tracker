// resend-webhook — receives Resend delivery events (delivered/bounced/complained/…)
// and logs them to public.email_events. Deployed to Supabase (verify_jwt=false, since
// Resend calls it without a Supabase JWT). Set RESEND_WEBHOOK_SECRET (the signing
// secret Resend shows when you create the webhook) to enforce Svix signature checks.
import { createClient } from "npm:@supabase/supabase-js@2";
import { Webhook } from "npm:svix";

const supabase = createClient(
  Deno.env.get("SUPABASE_URL")!,
  Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!,
);

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") {
    return new Response("resend-webhook up", { status: 200 });
  }
  const body = await req.text();

  // Verify the Svix signature when the signing secret is configured. Until the
  // secret is set (RESEND_WEBHOOK_SECRET), accept-and-log so setup isn't blocked.
  const secret = Deno.env.get("RESEND_WEBHOOK_SECRET");
  let verified = false;
  if (secret) {
    try {
      new Webhook(secret).verify(body, {
        "svix-id": req.headers.get("svix-id") ?? "",
        "svix-timestamp": req.headers.get("svix-timestamp") ?? "",
        "svix-signature": req.headers.get("svix-signature") ?? "",
      });
      verified = true;
    } catch (_e) {
      return new Response("invalid signature", { status: 401 });
    }
  }

  let evt: any;
  try {
    evt = JSON.parse(body);
  } catch (_e) {
    return new Response("bad json", { status: 400 });
  }
  const d = evt.data ?? {};
  const row = {
    event_type: evt.type ?? "unknown",
    email: Array.isArray(d.to) ? d.to[0] : (d.to ?? null),
    email_id: d.email_id ?? null,
    subject: d.subject ?? null,
    bounce_type: d.bounce?.type ?? d.bounce?.subType ?? null,
    reason: d.bounce?.message ?? d.reason ?? null,
    event_at: evt.created_at ?? null,
    raw: evt,
  };
  const { error } = await supabase.from("email_events").insert(row);
  if (error) {
    return new Response("db error: " + error.message, { status: 500 });
  }
  return new Response(JSON.stringify({ ok: true, verified }), {
    headers: { "Content-Type": "application/json" },
  });
});
