// پیام فرم نظر را از deepbreathbook.com می‌گیرد، به فرم Netlify می‌دهد و فقط اگر واقعاً ثبت شد ok برمی‌گرداند.
// مسیر "/" برای صفحه‌های قدیمی است که هنوز در مرورگر خواننده مانده‌اند.
const H = { "access-control-allow-origin": "*", "content-type": "application/json", "cache-control": "no-store" };
const out = (status, ok) => new Response(JSON.stringify({ ok }), { status, headers: H });
export default async (req) => {
  try {
    const body = await req.text();
    const f = new URLSearchParams(body);
    if (body.length > 200000 || f.get("form-name") !== "feedback" || !(f.get("text") || "").trim()) return out(400, false);
    const r = await fetch(new URL("/__forms.html", req.url), { method: "POST", redirect: "manual", headers: { "content-type": "application/x-www-form-urlencoded" }, body });
    return r.status === 200 ? out(200, true) : out(502, false);
  } catch (e) { return out(502, false); }
};
export const config = { path: ["/fb", "/"], method: "POST" };
