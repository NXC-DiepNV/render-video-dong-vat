import { NextRequest } from "next/server";
export const dynamic = "force-dynamic";
async function proxy(request: NextRequest) {
  const origin = process.env.WEB_ORIGIN || "http://127.0.0.1:3100";
  const headers = new Headers();
  const fail = (message: string, status: number) =>
    Response.json(
      {
        code: "proxy",
        trace_id: crypto.randomUUID(),
        message,
        retryable: status >= 500,
      },
      { status },
    );
  const write = request.method !== "GET";
  const configured = new URL(origin);
  const host = request.headers.get("host");
  const allowedHosts = new Set([configured.host]);
  if (["127.0.0.1", "localhost"].includes(configured.hostname)) {
    const alias = new URL(configured);
    alias.hostname =
      configured.hostname === "localhost" ? "127.0.0.1" : "localhost";
    allowedHosts.add(alias.host);
  }
  if (
    !host ||
    !allowedHosts.has(host) ||
    (write &&
      request.headers.get("origin") !== configured.protocol + "//" + host)
  )
    return fail("Địa chỉ truy cập không hợp lệ.", 403);
  for (const header of [
    "range",
    "if-range",
    "content-type",
    "idempotency-key",
  ]) {
    const value = request.headers.get(header);
    if (value) headers.set(header, value);
  }
  if (write) headers.set("origin", origin);
  if (write && Number(request.headers.get("content-length") ?? "0") > 16384)
    return fail("Dữ liệu quá dài.", 422);
  const body = write ? await request.text() : undefined;
  if (body && body.length > 16384) return fail("Dữ liệu quá dài.", 422);
  try {
    const result = await fetch(
      (process.env.INTERNAL_API_URL || "http://api:8000") +
        request.nextUrl.pathname +
        request.nextUrl.search,
      {
        method: request.method,
        headers,
        body,
        cache: "no-store",
        redirect: "error",
        signal: request.signal,
      },
    );
    const out = new Headers({
      "Cache-Control": "private, no-store",
      "X-Content-Type-Options": "nosniff",
    });
    for (const name of [
      "content-type",
      "content-disposition",
      "content-range",
      "accept-ranges",
      "content-length",
      "etag",
      "last-modified",
      "x-trace-id",
    ]) {
      const value = result.headers.get(name);
      if (value) out.set(name, value);
    }
    return new Response(result.body, { status: result.status, headers: out });
  } catch {
    return fail("Chưa kết nối được máy chủ dựng phim.", 503);
  }
}
export { proxy as GET, proxy as POST, proxy as PATCH };
