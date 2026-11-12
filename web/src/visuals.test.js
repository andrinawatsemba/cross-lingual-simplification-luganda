import test from "node:test";
import assert from "node:assert/strict";
import { statSync, readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

import visuals, { moduleCover } from "./visuals.js";

const REQUIRED = [
  "logo",
  "logo-topbar",
  "welcome-hero",
  "course-home",
  "module-1-cover",
  "module-2-cover",
  "module-3-cover",
  "not-available",
  "favicon",
];

function filePath(file) {
  return fileURLToPath(new URL(`./assets/visuals/${file}`, import.meta.url));
}

test("every picture slot is described", () => {
  for (const name of REQUIRED) {
    const slot = visuals[name];
    assert.ok(slot, `missing slot ${name}`);
    assert.ok(slot.file, `${name} has no file`);
    assert.ok(slot.role, `${name} has no role`);
    assert.ok(slot.width > 0 && slot.height > 0, `${name} has no size`);
    assert.ok(slot.maxKB > 0, `${name} has no size limit`);
    const decorative = name === "favicon" || name === "logo-topbar";
    if (!decorative) assert.ok(slot.alt.trim() !== "", `${name} has no alt text`);
  }
});

test("every prepared picture exists and stays under its limit", () => {
  for (const name of REQUIRED) {
    const slot = visuals[name];
    const path = filePath(slot.file);
    const size = statSync(path).size;
    assert.ok(size > 0, `${slot.file} is empty`);
    assert.ok(
      size <= slot.maxKB * 1024,
      `${slot.file} is ${(size / 1024).toFixed(1)} KB, over ${slot.maxKB} KB`,
    );
  }
});

test("the paper grain tile is under 5 KB", () => {
  const size = statSync(filePath("grain.png")).size;
  assert.ok(size < 5 * 1024, `grain.png is ${(size / 1024).toFixed(1)} KB`);
});

test("index.html links the favicon and the navy theme colour", () => {
  const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
  assert.match(html, /visuals\/favicon\.png/);
  assert.match(html, /theme-color" content="#0C2334"/i);
});

test("module ids map to covers, unknown ids do not", () => {
  assert.equal(moduleCover("M1"), visuals["module-1-cover"]);
  assert.equal(moduleCover("m2"), visuals["module-2-cover"]);
  assert.equal(moduleCover(" M3 "), visuals["module-3-cover"]);
  assert.equal(moduleCover("M9"), null);
  assert.equal(moduleCover(null), null);
});
