import test from "node:test";
import assert from "node:assert/strict";
import { readdirSync, readFileSync } from "node:fs";
import { basename, join } from "node:path";
import { fileURLToPath } from "node:url";

import {
  CONTINUE_LUG,
  KEY_WORDS_LUG,
  NOT_AVAILABLE_LUG,
  cardFacts,
  continueLabel,
  keyWordsLabel,
  notAvailableMessage,
  progressFacts,
} from "./copy.js";

test("card facts show numbers only in Luganda", () => {
  assert.equal(cardFacts("lug", 6, 10), "6 · ~10 min");
  assert.equal(cardFacts("eng", 6, 10), "6 lessons · about 10 min");
  assert.equal(cardFacts("eng", 1, 2), "1 lesson · about 2 min");
});

test("progress facts show numbers only in Luganda", () => {
  assert.equal(progressFacts("lug", 2, 6), "2 / 6");
  assert.equal(progressFacts("eng", 2, 6), "2 of 6 done");
});

test("the continue label waits for Andy's Luganda", () => {
  assert.equal(continueLabel("lug"), CONTINUE_LUG);
  assert.match(CONTINUE_LUG, /^\[LUG: .+\]$/);
  assert.equal(continueLabel("eng"), "Continue where you left off");
});

test("the not-available message is Andy's sentence, still visually bracketed", () => {
  assert.equal(NOT_AVAILABLE_LUG, "[Lino Essomo Teliliwo: This lesson is not available.]");
  assert.match(NOT_AVAILABLE_LUG, /^\[.+\]$/);
  assert.equal(notAvailableMessage("lug"), NOT_AVAILABLE_LUG);
  assert.equal(notAvailableMessage("eng"), "This lesson is not available.");
});

test("the key words label waits for Andy's Luganda", () => {
  assert.equal(keyWordsLabel("lug"), KEY_WORDS_LUG);
  assert.match(KEY_WORDS_LUG, /^\[LUG: .+\]$/);
  assert.equal(keyWordsLabel("eng"), "Key words");
});

function sourceFiles(dir) {
  return readdirSync(dir, { withFileTypes: true }).flatMap((entry) => {
    const path = join(dir, entry.name);
    if (entry.isDirectory()) return sourceFiles(path);
    return /\.(js|jsx|css|html)$/.test(entry.name) && !entry.name.endsWith(".test.js")
      ? [path]
      : [];
  });
}

test("bracketed Luganda text lives only in copy.js", () => {
  const src = fileURLToPath(new URL(".", import.meta.url));
  const hits = sourceFiles(src)
    .filter((path) => readFileSync(path, "utf8").includes("[LUG:"))
    .map((path) => basename(path));
  assert.deepEqual(hits, ["copy.js"]);
});
