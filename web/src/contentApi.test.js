import test from "node:test";
import assert from "node:assert/strict";

import {
  LANGUAGE_KEY,
  PROGRESS_KEY,
  createContentApi,
  normalizeCourse,
  normalizeProgress,
  readingMinutes,
} from "./contentApi.js";

function memoryStorage(initial = {}) {
  const data = new Map(Object.entries(initial));
  return {
    getItem: (key) => (data.has(key) ? data.get(key) : null),
    setItem: (key, value) => data.set(key, String(value)),
    removeItem: (key) => data.delete(key),
    value: (key) => data.get(key),
  };
}

function lesson(id, words) {
  return { id, versions: { lug: { text: Array(words).fill("kigambo").join(" ") } } };
}

test("progress starts empty and normalises what is stored", () => {
  assert.deepEqual(normalizeProgress(undefined), { completed: [], lastModule: null });
  assert.deepEqual(normalizeProgress({ completed: ["m1l1", "m1l1", 7, " "], lastModule: " M1 " }), {
    completed: ["m1l1"],
    lastModule: "M1",
  });
});

test("marking a lesson done keeps one copy and remembers the module", () => {
  const storage = memoryStorage();
  const api = createContentApi({ storage });

  api.markLessonDone("M1L1", "M1");
  api.markLessonDone("m1l1", "M1");
  api.markLessonDone("M1L2", "M1");

  assert.deepEqual(api.getProgress(), { completed: ["M1L1", "M1L2"], lastModule: "M1" });
  const saved = JSON.parse(storage.value(PROGRESS_KEY));
  assert.deepEqual(saved, { completed: ["M1L1", "M1L2"], lastModule: "M1" });
});

test("broken or missing progress falls back to empty", () => {
  const storage = memoryStorage({ [PROGRESS_KEY]: "{not json" });
  const api = createContentApi({ storage });
  assert.deepEqual(api.getProgress(), { completed: [], lastModule: null });
});

test("clearProgress removes the stored key", () => {
  const storage = memoryStorage();
  const api = createContentApi({ storage });
  api.markLessonDone("M2L1", "M2");
  api.clearProgress();
  assert.deepEqual(api.getProgress(), { completed: [], lastModule: null });
  assert.equal(storage.value(PROGRESS_KEY), undefined);
});

test("reading time counts words at 60 per minute, at least one minute", () => {
  assert.equal(readingMinutes([lesson("a", 10)], "lug"), 1);
  assert.equal(readingMinutes([lesson("a", 61)], "lug"), 2);
  assert.equal(readingMinutes([lesson("a", 60), lesson("b", 120)], "lug"), 1 + 2);
  assert.equal(readingMinutes([], "lug"), 0);
});

test("the language choice starts in Luganda and survives a reload", () => {
  const storage = memoryStorage();
  const first = createContentApi({ storage });
  assert.equal(first.getLanguage(), "lug");

  first.setLanguage("eng");
  assert.equal(storage.value(LANGUAGE_KEY), "eng");
  assert.equal(createContentApi({ storage }).getLanguage(), "eng");

  first.setLanguage("fr");
  assert.equal(first.getLanguage(), "lug");
});

test("a corrupt saved language falls back to Luganda", () => {
  const storage = memoryStorage({ [LANGUAGE_KEY]: "sw" });
  assert.equal(createContentApi({ storage }).getLanguage(), "lug");
});

function rawLesson(engTerms, lugTerms) {
  return {
    id: "M1L1",
    order: 1,
    keyTerms: ["AI", " "],
    versions: {
      eng: { title: "Title", text: "Text.", stage: "approved", keyTerms: engTerms },
      lug: { title: "Title", text: "Text.", stage: "approved", keyTerms: lugTerms },
    },
  };
}

function rawCourse(raw) {
  return {
    modules: [
      {
        id: "M1",
        order: 1,
        versions: {
          eng: { name: "Module", stage: "approved" },
          lug: { name: "Module", stage: "approved" },
        },
        lessons: [raw],
      },
    ],
  };
}

test("per-language key terms keep term and explanation and drop broken entries", () => {
  const course = normalizeCourse(
    rawCourse(
      rawLesson(
        [
          { term: "AI", explanation: "Computer systems that can think." },
          { term: "", explanation: "No term." },
          { term: "AI", explanation: "  " },
          "not an entry",
        ],
        [{ term: "LUG_TERM", explanation: "LUG_EXPLANATION" }],
      ),
    ),
  );

  const lesson = course.modules[0].lessons[0];
  assert.deepEqual(lesson.keyTerms, ["AI"]);
  assert.deepEqual(lesson.versions.eng.keyTerms, [
    { term: "AI", explanation: "Computer systems that can think." },
  ]);
  assert.deepEqual(lesson.versions.lug.keyTerms, [
    { term: "LUG_TERM", explanation: "LUG_EXPLANATION" },
  ]);
});

test("older site data without per-language key terms normalises to empty lists", () => {
  const course = normalizeCourse(rawCourse(rawLesson(undefined, undefined)));

  const lesson = course.modules[0].lessons[0];
  assert.deepEqual(lesson.versions.eng.keyTerms, []);
  assert.deepEqual(lesson.versions.lug.keyTerms, []);
});

