import test from "node:test";
import assert from "node:assert/strict";

import { parseHash, resolveRoute, routeHash } from "./router.js";

const COURSE = {
  modules: [
    {
      id: "M1",
      lessons: [{ id: "M1L1" }, { id: "M1L2" }],
    },
    {
      id: "M2",
      lessons: [{ id: "M2L1" }],
    },
  ],
};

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

test("resolveRoute finds approved modules and lessons whatever the case", () => {
  assert.equal(resolveRoute(COURSE, { name: "welcome" }).name, "welcome");
  assert.equal(resolveRoute(COURSE, { name: "home" }).name, "home");

  const module = resolveRoute(COURSE, { name: "module", id: "m1" });
  assert.equal(module.name, "module");
  assert.equal(module.module.id, "M1");

  const lesson = resolveRoute(COURSE, { name: "lesson", id: "m2l1" });
  assert.equal(lesson.name, "lesson");
  assert.equal(lesson.lesson.id, "M2L1");
  assert.equal(lesson.module.id, "M2");
});

test("a missing or unknown link never resolves to content", () => {
  assert.equal(resolveRoute(COURSE, { name: "module", id: "M9" }).name, "notAvailable");
  assert.equal(resolveRoute(COURSE, { name: "lesson", id: "M1L9" }).name, "notAvailable");
  assert.equal(resolveRoute(COURSE, { name: "notFound" }).name, "notAvailable");
  assert.equal(resolveRoute({ modules: [] }, { name: "lesson", id: "M1L1" }).name, "notAvailable");
});
