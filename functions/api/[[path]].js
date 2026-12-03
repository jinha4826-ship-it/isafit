// 이사핏 API 프록시 (Cloudflare Pages Function)
// 실제 API 서버 주소는 Pages 프로젝트의 환경 변수(APT_UPSTREAM)에만 보관하고,
// 브라우저에는 같은 출처의 /api/* 경로만 노출한다.
const FORWARD_SKIP = new Set([
  "host", "origin", "referer", "cookie",
  "cf-connecting-ip", "cf-ipcountry", "cf-ray", "cf-visitor", "cdn-loop",
  "x-forwarded-proto", "x-real-ip", "true-client-ip", "x-forwarded-for"
]);
const PASS_HEADERS = ["content-type", "cache-control", "content-disposition", "etag", "last-modified"];

function errorBody(code, status) {
  return new Response(JSON.stringify({ error: code }), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" }
  });
}

export async function onRequest(context) {
  const { request, env } = context;
  const upstream = String(env.APT_UPSTREAM || "").replace(/\/+$/, "");
  if (!upstream) return errorBody("API_NOT_CONFIGURED", 500);

  const url = new URL(request.url);
  const path = url.pathname.replace(/^\/api/, "") || "/";
  const target = upstream + path + url.search;

  const headers = new Headers();
  for (const [k, v] of request.headers) {
    if (!FORWARD_SKIP.has(k.toLowerCase())) headers.set(k, v);
  }

  const init = { method: request.method, headers, redirect: "follow" };
  if (request.method !== "GET" && request.method !== "HEAD") {
    init.body = await request.arrayBuffer();
  }

  let res;
  try {
    res = await fetch(target, init);
  } catch (e) {
    return errorBody("UPSTREAM_UNREACHABLE", 502);
  }

  const out = new Headers();
  for (const h of PASS_HEADERS) {
    const v = res.headers.get(h);
    if (v) out.set(h, v);
  }
  out.set("x-content-type-options", "nosniff");
  if (!out.has("cache-control")) out.set("cache-control", "no-store");
  return new Response(res.body, { status: res.status, headers: out });
}
