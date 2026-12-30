const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
(async () => {
  fs.mkdirSync("../../runs",{recursive:true});
  const browser = await chromium.launch({
    channel: process.env.BROWSER || "chrome",
    headless: true,
  });
  try {
    const p = await browser.newPage({
      baseURL: "http://127.0.0.1:3100",
      viewport: { width: 1440, height: 960 },
    });
    p.on("pageerror", (err) => console.error(err.message));
    await p.goto("/");
    await p.locator(".suggestion").first().waitFor();
    for (const width of [1440, 360, 390, 768]) {
      await p.setViewportSize({ width, height: 940 });
      await p.screenshot({ path: "../../runs/home" + width + ".png" });
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    console.log("home OK");
    await p.setViewportSize({ width: 1440, height: 960 });
    if (process.env.CREATE_MOVIE) {
      await p.locator(".suggestion").nth(1).click();
      await p.getByRole("button", { name: "Tạo video" }).dblclick();
      await p.waitForURL("**/runs/*");
      console.log("browser run", p.url());
      fs.writeFileSync("../../runs/browser-id", p.url().split("/").pop());
      await p.reload();
      await p.locator(".pill").waitFor();
    }
    const rows=await (await p.request.get("/api/v1/runs?limit=100")).json();
    const rid=process.env.RUN_ID||rows.items.find(r=>r.state==="ready"&&r.duration_s===88&&r.scene_count===15&&r.version===1)?.run_id;
    assert(rid,"Cần một lần dựng tilapia đã hoàn tất");
    await p.goto("/runs/" + rid);
    await p.reload();
    const video = p.locator("video");
    await video.waitFor({ timeout: 60000 });
    await p.waitForFunction(
      () => document.querySelector("video")?.readyState >= 1,
    );
    for (const [id, t] of [
      ["08", 40],
      ["14", 77],
    ]) {
      await p
        .getByRole("button", { name: "Tua cảnh " + id, exact: true })
        .click();
      await p.waitForFunction(
        (expected) =>
          Math.abs(document.querySelector("video").currentTime - expected) <
          0.1,
        t,
      );
    }
    await p.getByRole("button", { name: "Bản sạch" }).click();
    await p.waitForFunction(
      () =>
        document.querySelector("video").readyState > 0 &&
        Math.abs(document.querySelector("video").currentTime - 77) < 0.1,
    );
    const url = await video.getAttribute("src");
    const response = await p.request.get(url, {
      headers: { Range: "bytes=5-100" },
    });
    assert.equal(response.status(), 206);
    assert.equal((await response.body()).length, 96);
    assert.equal(
      (
        await p.request.get(url, { headers: { Range: "bytes=9999999999-" } })
      ).status(),
      416,
    );
    await p.waitForFunction(
      () => document.querySelector("video").readyState >= 2,
    );
    await video.evaluate((v) => {
      v.muted = true;
      return v.play();
    });
    await p.waitForFunction(
      () => document.querySelector("video").currentTime > 77.2,
    );
    await video.evaluate((v) => v.pause());
    await p.screenshot({ path: "../../runs/review.png" });
    await p.getByRole("button", { name: "Tệp", exact: true }).click();
    const zip = await p.getByText("Dự án ZIP").getAttribute("href");
    assert.equal(
      (await (await p.request.get(zip)).body()).subarray(0, 2).toString(),
      "PK",
    );
    await p.getByText("Kịch bản", { exact: true }).click();
    await p.getByLabel("Lời kể").waitFor();
    for (const width of [360, 390, 768, 1440]) {
      await p.setViewportSize({ width, height: 940 });
      assert(
        await p.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      );
    }
    if (process.env.EDIT_MOVIE) {
      await p
        .getByLabel("Lời kể")
        .fill("Nhớ nó hông?\nTưởng bị ăn.\nAi ngờ…\nvô miệng mẹ\n*trốn!*");
      await p.getByText("Lưu thành phiên bản mới").click();
      await p.waitForURL((u) => !u.pathname.endsWith(rid));
      fs.writeFileSync("../../runs/edit-id", p.url().split("/").pop());
      console.log("edit", p.url());
    }
    console.log("review OK");
  } finally {
    await browser.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
