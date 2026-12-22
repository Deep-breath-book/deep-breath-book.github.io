// راه دوم پخش صدا: همان فایل Release گیت‌هاب، با نوع درست (audio/mpeg) برای مرورگرهایی که فایل مستقیم را نمی‌پذیرند
export default async (req) => {
  const m = new URL(req.url).pathname.match(/^\/audio\/(v(?:0[1-9]|10))\/(v\d\d-(?:start|end|c\d\d)-p\d\d-farid\.mp3)$/);
  if (!m || (req.method !== "GET" && req.method !== "HEAD")) return new Response("not found", { status: 404 });
  const range = req.headers.get("range");
  const r = await fetch(`https://github.com/Deep-breath-book/deep-breath-book.github.io/releases/download/audio-${m[1]}/${m[2]}`, { headers: range ? { range } : {} });
  if (!r.ok) return new Response("not found", { status: 404 });
  const h = new Headers({ "content-type": "audio/mpeg", "accept-ranges": "bytes", "access-control-allow-origin": "*", "cache-control": "public, max-age=3600" });
  for (const k of ["content-length", "content-range"]) if (r.headers.get(k)) h.set(k, r.headers.get(k));
  return new Response(req.method === "HEAD" ? null : r.body, { status: r.status, headers: h });
};
export const config = { path: "/audio/*" };
