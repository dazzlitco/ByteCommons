// ByteCommons — lead form endpoint (Cloudflare Pages Function)
// POST /api/lead with JSON {name, email, phone, website, message, services, page}
// Emails the lead via Resend and mirrors it into the "Website Lead
// Intelligence" Google Sheet ("ByteCommons" tab).
// Env vars (Cloudflare Pages > Settings > Environment variables):
//   RESEND_API_KEY  (required for email; domain must be verified in Resend)
//   APPS_SCRIPT_URL (required for the sheet mirror)
const RECIPIENTS = ['hello@bytecommons.com', 'anjamjaved1@yahoo.com'];
const FROM = 'ByteCommons Website <enquiries@bytecommons.com>';
const TAB = 'ByteCommons';
const SOURCE = 'bytecommons-lead-form';

export async function onRequestPost(context) {
  const { request, env } = context;
  const json = (obj, status) => new Response(JSON.stringify(obj), {
    status, headers: { 'Content-Type': 'application/json' }
  });
  let data;
  try { data = await request.json(); } catch { return json({ ok: false, error: 'bad_json' }, 400); }
  if (data.company_website_alt) return json({ ok: true }); // honeypot
  const clean = (v, n) => (v || '').toString().replace(/[\r\n]+/g, ' ').trim().slice(0, n);
  const name = clean(data.name, 120);
  const email = clean(data.email, 160);
  if (!email || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
    return json({ ok: false, error: 'validation' }, 422);
  }
  const phone = clean(data.phone, 60);
  const website = clean(data.website || data.url, 300);
  const message = clean(data.message || data.business, 2000);
  const services = Array.isArray(data.services)
    ? data.services.map(s => clean(s, 60)).filter(Boolean).join(', ')
    : clean(data.services, 300);
  const page = clean(data.page, 300) || (request.headers.get('referer') || '');
  const submittedAt = new Date().toISOString();

  let emailed = false;
  if (env.RESEND_API_KEY) {
    const text = 'New lead from the ByteCommons website\n\n' +
      [['Name', name], ['Email', email], ['Phone', phone], ['Website', website],
       ['Services', services], ['Message', message], ['Page', page], ['Submitted at', submittedAt]]
        .map(([k, v]) => k + ': ' + (v || '—')).join('\n') +
      '\n\nReply to this email to answer the lead (Reply-To is the visitor).';
    try {
      const r = await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: { 'Authorization': 'Bearer ' + env.RESEND_API_KEY, 'Content-Type': 'application/json' },
        body: JSON.stringify({
          from: FROM, to: RECIPIENTS, reply_to: email,
          subject: 'New lead — ' + (name || email) + ' — ByteCommons', text
        })
      });
      emailed = r.ok;
    } catch { emailed = false; }
  }

  let sheeted = false;
  if (env.APPS_SCRIPT_URL) {
    try {
      const r = await fetch(env.APPS_SCRIPT_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          submitted_at: submittedAt, name, email, phone, url: website,
          business: message, managed: '', services, page,
          source: SOURCE, website_tab: TAB
        })
      });
      sheeted = r.ok;
    } catch { sheeted = false; }
  }

  if (!emailed && !sheeted) return json({ ok: false, error: 'not_configured' }, 503);
  return json({ ok: true, emailed, sheeted });
}
