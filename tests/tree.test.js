// Tests for the web 3D tree logic. Run: node tests/tree.test.js
"use strict";

const assert = require("assert");
const tree = require("../app.js");

let passed = 0;
function check(name, fn) {
  fn();
  passed++;
  console.log("ok - " + name);
}

check("tree is made of many 3D points", () => {
  const points = tree.makeTree3D(42);
  assert.ok(points.length > 800, "expected >800 points, got " + points.length);
  points.forEach((p) => {
    ["x", "y", "z"].forEach((k) =>
      assert.ok(Number.isFinite(p[k]), "point coordinate not finite"));
    assert.ok(p.ch && p.kind, "point missing ch/kind");
  });
});

check("exactly one star, on top centre", () => {
  const stars = tree.makeTree3D(42).filter((p) => p.kind === "star");
  assert.strictEqual(stars.length, 1);
  assert.strictEqual(stars[0].x, 0);
  assert.strictEqual(stars[0].z, 0);
  const maxLeafY = Math.max(
    ...tree.makeTree3D(42).filter((p) => p.kind.startsWith("leaf"))
      .map((p) => p.y));
  assert.ok(stars[0].y > maxLeafY, "star must be above the foliage");
});

check("same seed makes the same tree", () => {
  assert.strictEqual(
    JSON.stringify(tree.makeTree3D(42)),
    JSON.stringify(tree.makeTree3D(42)));
});

check("different seed changes decorations", () => {
  assert.notStrictEqual(
    JSON.stringify(tree.makeTree3D(42)),
    JSON.stringify(tree.makeTree3D(7)));
});

check("tree has red leaves, snow, lights, ornaments, trunk", () => {
  const kinds = new Set(tree.makeTree3D(42).map((p) => p.kind));
  ["leaf_dark", "leaf", "leaf_light", "snow", "light", "star", "trunk"]
    .forEach((k) => assert.ok(kinds.has(k), "missing kind " + k));
  assert.ok(kinds.has("ornament_red") || kinds.has("ornament_gold"));
  // Red theme: leaf colours are red-dominant, snow is white.
  ["leaf_dark", "leaf", "leaf_light"].forEach((k) => {
    const n = parseInt(tree.COLOURS[k].slice(1), 16);
    assert.ok(((n >> 16) & 255) > ((n >> 8) & 255),
      k + " should be red-dominant");
  });
  assert.strictEqual(tree.COLOURS.snow, "#ffffff");
});

check("cone is wide at the bottom and narrow at the top", () => {
  assert.ok(tree.coneRadius(0) > 0.9);
  assert.ok(tree.coneRadius(0.99) < 0.35);
  assert.ok(tree.coneRadius(0) > tree.coneRadius(0.5));
  assert.ok(tree.coneRadius(0.5) > tree.coneRadius(0.99));
});

check("foliage points sit on the cone surface", () => {
  tree.makeTree3D(42)
    .filter((p) => p.kind.startsWith("leaf") || p.kind === "light")
    .forEach((p) => {
      const r = Math.hypot(p.x, p.z);
      const expected = tree.coneRadius(Math.max(0, Math.min(1, p.y)));
      // Wide bounds: tier ledges + jitter move points off the smooth cone.
      assert.ok(r > expected * 0.6 && r < expected * 1.65,
        "point off cone: r=" + r + " expected~" + expected);
    });
});

check("growth stages appear in order", () => {
  assert.deepStrictEqual(tree.visibleKinds(0), {});
  assert.ok(tree.visibleKinds(0.05).trunk);
  assert.ok(!tree.visibleKinds(0.5).star);
  assert.ok(tree.visibleKinds(0.6).snow);
  assert.ok(tree.visibleKinds(0.7).light);
  assert.ok(tree.visibleKinds(0.85).ornament_red);
  assert.ok(tree.visibleKinds(1).star);
});

check("growth height only rises", () => {
  let last = 0;
  for (let p = 0; p <= 20; p++) {
    const h = tree.growthHeight(p / 20);
    assert.ok(h >= last);
    last = h;
  }
  assert.strictEqual(last, 1);
});

check("projection: near points scale bigger than far points", () => {
  const near = tree.projectPoint({ x: 0, y: 0.5, z: 0.9 }, 0, 0);
  const far = tree.projectPoint({ x: 0, y: 0.5, z: -0.9 }, 0, 0);
  assert.ok(near.scale > far.scale);
  assert.ok(near.z > far.z);
});

check("rotation moves a point around the tree", () => {
  const p = { x: 1, y: 0.5, z: 0 };
  const front = tree.projectPoint(p, 0, 0);
  const side = tree.projectPoint(p, -Math.PI / 2, 0);
  const back = tree.projectPoint(p, Math.PI, 0);
  assert.ok(front.x > 0.9, "starts on the right");
  assert.ok(Math.abs(side.x) < 0.01, "quarter turn faces camera");
  assert.ok(side.z > 0.9, "quarter turn is nearest");
  assert.ok(back.x < -0.9, "half turn is on the left");
});

check("depth shading darkens far colours, brightens near ones", () => {
  assert.strictEqual(tree.shadeColour("#d92323", 0), "rgb(0,0,0)");
  assert.strictEqual(tree.shadeColour("#d92323", 1), "rgb(217,35,35)");
  assert.strictEqual(tree.shadeColour("#d92323", 2), "rgb(255,255,255)");
});

check("lights change colour with tick", () => {
  const point = { ch: "•", kind: "light", phase: 0 };
  assert.notStrictEqual(
    tree.cellColour(point, 0), tree.cellColour(point, 1));
});

check("snow falls and wraps back to the top", () => {
  const flakes = tree.makeSnow(5, 100, 100, tree.makeRandom(3));
  flakes[0].y = 200; // below the screen
  tree.moveSnow(flakes, 100, 100, 0);
  assert.ok(flakes[0].y < 0, "flake should wrap to top");
});

console.log("\n" + passed + " tests passed");
