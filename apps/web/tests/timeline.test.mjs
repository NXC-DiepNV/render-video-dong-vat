import { test } from "node:test";
import assert from "node:assert/strict";
import { activeScene, at } from "../src/features/review/timeline.mjs";
test("Tua đúng biên và cuối phim", () => {
  const scenes = [
    { first: 0, stop: 1200 },
    { first: 1200, stop: 2310 },
    { first: 2310, stop: 2640 },
  ];
  assert.equal(at(scenes[1]), 40);
  assert.equal(at(scenes[2]), 77);
  assert.equal(activeScene(scenes, 40), 1);
  assert.equal(activeScene(scenes, 77), 2);
  assert.equal(activeScene(scenes, 88), 2);
});
