// ByteCommons: keep the Pages deployment host out of search indexes.
// Only bytecommons.com should be indexed. This middleware adds
// X-Robots-Tag: noindex, nofollow to every response on
// bytecommons.pages.dev and its preview subdomains, and serves a
// disallow-all robots.txt there. All other hosts pass through untouched.
export async function onRequest(context) {
  const url = new URL(context.request.url);
  const host = url.hostname;
  const isPagesDev = host === "bytecommons.pages.dev" || host.endsWith(".bytecommons.pages.dev");
  if (!isPagesDev) {
    return context.next();
  }
  if (url.pathname === "/robots.txt") {
    return new Response("User-agent: *\nDisallow: /\n", {
      headers: {
        "content-type": "text/plain; charset=utf-8",
        "x-robots-tag": "noindex, nofollow",
      },
    });
  }
  const response = await context.next();
  const headers = new Headers(response.headers);
  headers.set("x-robots-tag", "noindex, nofollow");
  return new Response(response.body, { status: response.status, headers });
}
