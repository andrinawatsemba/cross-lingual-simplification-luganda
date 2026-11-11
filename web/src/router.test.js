import test from "node:test";
import assert from "node:assert/strict";

import { parseHash, routeHash } from "./router.js";

test("the welcome screen is the default route", () => {
  assert.deepEqual(parseHash(""), { name: "welcome" });
  assert.deepEqual(parseHash("#"), { name: "welcome" });
  assert.deepEqual(parseHash("#/"), { name: "welcome" });
});

test("course and module-list hashes parse", () => {
  assert.deepEqual(parseHash("#/course"), { name: "home" });
  assert.deepEqual(parseHash("#/modules"), { name: "modules" });
  assert.deepEqual(parseHash("#/Course"), { name: "home" });
});

test("module and lesson hashes keep the id as written", () => {
  assert.deepEqual(parseHash("#/module/M1"), { name: "module", id: "M1" });
  assert.deepEqual(parseHash("#/lesson/m1l2"), { name: "lesson", id: "m1l2" });
  assert.deepEqual(parseHash("#/lesson/M1L2"), { name: "lesson", id: "M1L2" });
});

test("an unknown or malformed hash is not found", () => {
  assert.equal(parseHash("#/nope").name, "notFound");
  assert.equal(parseHash("#/module").name, "notFound");
  assert.equal(parseHash("#/module/M1/extra").name, "notFound");
  assert.equal(parseHash("#/lesson/").name, "notFound");
});

test("routeHash builds lower-case links", () => {
  assert.equal(routeHash({ name: "welcome" }), "#/");
  assert.equal(routeHash({ name: "home" }), "#/course");
  assert.equal(routeHash({ name: "modules" }), "#/modules");
  assert.equal(routeHash({ name: "module", id: "M1" }), "#/module/m1");
  assert.equal(routeHash({ name: "lesson", id: "M1L2" }), "#/lesson/m1l2");
  assert.equal(routeHash(undefined), "#/");
});
