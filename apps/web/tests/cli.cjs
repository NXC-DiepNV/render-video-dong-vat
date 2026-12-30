// Exercise the production UI with simulated health responses. Run after npm run build.
const { chromium } = require("playwright");
const { spawn } = require("node:child_process");
const { cpSync } = require("node:fs");
const assert = require("node:assert/strict");
const { setTimeout: wait } = require("node:timers/promises");
const port = process.env.STUDIO_UI_TEST_PORT || "3196";
const baseURL = "http://127.0.0.1:" + port;

async function main() {
  for (const dir of ["public", ".next/static"])
    cpSync(dir, ".next/standalone/" + dir, { recursive: true });
  const server = spawn(process.execPath, [".next/standalone/server.js"], {
    windowsHide: true,
    stdio: "inherit",
    env: {
      NODE_ENV: "production",
      HOSTNAME: "127.0.0.1",
      PORT: port,
      PATH: process.env.PATH,
      SYSTEMROOT: process.env.SYSTEMROOT,
    },
  });
  let browser;
  try {
    for (let attempt = 0; attempt < 80; attempt++) {
      assert.equal(server.exitCode, null);
      if (
        await fetch(baseURL + "/settings")
          .then((r) => r.ok)
          .catch(() => false)
      )
        break;
      await wait(500);
    }
    browser = await chromium.launch({
      channel: process.env.BROWSER || "chrome",
      headless: true,
    });
    for (const [provider, label] of [
      ["codex_cli", "Codex CLI"],
      ["antigravity_cli", "Antigravity CLI"],
    ]) {
      const page = await browser.newPage({ baseURL });
      await page.route("**/api/v1/health", (r) =>
        r.fulfill({
          json: {
            status: "ok",
            provider,
            configured: true,
            models: ["curated", "default"],
            ai_worker: true,
            renderer: true,
            database: true,
            queue: true,
          },
        }),
      );
      await page.route("**/api/v1/runs*", (r) =>
        r.fulfill({ json: { items: [] } }),
      );
      await page.goto("/settings");
      await page.getByRole("heading", { name: label, exact: true }).waitFor();
      await page.getByText(/Kho dữ kiện có sẵn/).waitFor();
      await page.goto("/");
      await page.getByText(/CLI viết lời mới/).waitFor();
      assert.equal((await page.locator(".status").innerText()).trim(), label);
      await page.close();
      console.log(provider, "UI OK (synthetic health)");
    }
  } finally {
    server.kill();
    await browser?.close();
  }
}
main().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
