import test from "node:test";
import assert from "node:assert/strict";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";

import KeyWords from "./KeyWords.js";
import { KEY_WORDS_LUG } from "./copy.js";

function lesson(engTerms, lugTerms) {
  return {
    versions: {
      eng: { title: "Title", text: "Text.", stage: "approved", keyTerms: engTerms },
      lug: { title: "Title", text: "Text.", stage: "approved", keyTerms: lugTerms },
    },
  };
}

const ENG = [{ term: "AI", explanation: "Computer systems that can think." }];
const LUG = [{ term: "LUG_TERM", explanation: "LUG_EXPLANATION" }];

function render(value, lang) {
  return renderToStaticMarkup(createElement(KeyWords, { lesson: value, lang }));
}

test("English mode shows the term with its explanation underneath", () => {
  const html = render(lesson(ENG, LUG), "eng");

  assert.match(html, /<section class="key-words">/);
  assert.match(html, /<h3 class="key-words-title">Key words<\/h3>/);
  assert.match(html, /<dt class="key-words-term">AI<\/dt>/);
  assert.match(html, /<dd class="key-words-explain">Computer systems that can think\.<\/dd>/);
  assert.doesNotMatch(html, /LUG_EXPLANATION/);
});

test("Luganda mode shows only the approved Luganda entries and label", () => {
  const html = render(lesson(ENG, LUG), "lug");

  assert.match(html, new RegExp(`<h3 class="key-words-title">${escapeHtml(KEY_WORDS_LUG)}<\\/h3>`));
  assert.match(html, /<dt class="key-words-term">LUG_TERM<\/dt>/);
  assert.match(html, /<dd class="key-words-explain">LUG_EXPLANATION<\/dd>/);
  assert.doesNotMatch(html, /Computer systems/);
});

test("an empty list in either language shows nothing", () => {
  assert.equal(render(lesson(ENG, []), "lug"), "");
  assert.equal(render(lesson([], LUG), "eng"), "");
  assert.equal(render(lesson([], []), "lug"), "");
});

test("a lesson without key terms renders nothing", () => {
  assert.equal(render({ versions: {} }, "lug"), "");
  assert.equal(render(null, "eng"), "");
});

function escapeHtml(value) {
  const entities = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#x27;" };
  return value
    .replace(/[&<>"']/g, (char) => entities[char])
    .replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}
