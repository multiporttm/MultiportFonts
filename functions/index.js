// The bare cdn.multiportllc.com address shows a plain 404 page; every other host gets the normal homepage.
const PAGE = `<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Error 404 - File not found</title>
<style>html,body{height:100%;margin:0;background:#fff;color:#111;font-family:system-ui,-apple-system,"Segoe UI",sans-serif}body{display:flex;align-items:center;justify-content:center}h1{font-size:1.5rem;font-weight:600;margin:0}</style></head>
<body><h1>Error 404 - File not found</h1></body>
</html>`;

export function onRequest(context) {
  const host = new URL(context.request.url).hostname.toLowerCase();
  if (host === "cdn.multiportllc.com") {
    return new Response(PAGE, { status: 404, headers: { "Content-Type": "text/html; charset=utf-8", "Cache-Control": "public, max-age=3600" } });
  }
  return context.next();
}
