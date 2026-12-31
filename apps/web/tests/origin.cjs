// Run against local Studio. No run is created by these requests.
const assert = require("node:assert/strict");
const http = require("node:http");
const port = Number(process.env.STUDIO_UI_TEST_PORT || 3100);

function status(host, origin) {
  return new Promise((resolve, reject) => {
    const req = http.request(
      {
        hostname: "127.0.0.1",
        port,
        path:
          origin === undefined
            ? "/api/v1/health"
            : "/api/v1/runs/not-a-uuid/cancel",
        method: origin === undefined ? "GET" : "POST",
        headers: { host, ...(origin ? { origin } : {}) },
      },
      (res) => {
        res.resume();
        resolve(res.statusCode);
      },
    );
    req.on("error", reject);
    req.end();
  });
}
(async () => {
  for (const name of ["localhost", "127.0.0.1"]) {
    const host = name + ":" + port;
    assert.equal(await status(host), 200);
    assert.ok([404, 422].includes(await status(host, "http://" + host)));
    assert.equal(await status(host, "http://example.org"), 403);
    assert.equal(await status(host, ""), 403);
  }
  assert.equal(
    await status("localhost:" + port, "http://127.0.0.1:" + port),
    403,
  );
  assert.equal(await status("localhost:" + (port + 1)), 403);
  assert.equal(await status("example.org:" + port), 403);
  console.log("Loopback host and origin checks passed");
})();
