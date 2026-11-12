import test from "node:test";
import assert from "node:assert/strict";

import {
  CONTINUE_LUG,
  cardFacts,
  continueLabel,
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
