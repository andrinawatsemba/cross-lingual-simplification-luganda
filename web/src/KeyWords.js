import { createElement } from "react";

import { keyWordsLabel } from "./copy.js";

export function keyTermList(lesson, lang) {
  const entries = lesson?.versions?.[lang]?.keyTerms;
  return Array.isArray(entries) ? entries : [];
}

export default function KeyWords({ lesson, lang }) {
  const entries = keyTermList(lesson, lang);
  if (entries.length === 0) return null;
  return createElement(
    "section",
    { className: "key-words" },
    createElement("h3", { className: "key-words-title" }, keyWordsLabel(lang)),
    createElement(
      "dl",
      { className: "key-words-list" },
      entries.flatMap((entry, index) => [
        createElement("dt", { key: `term-${index}`, className: "key-words-term" }, entry.term),
        createElement(
          "dd",
          { key: `explain-${index}`, className: "key-words-explain" },
          entry.explanation,
        ),
      ]),
    ),
  );
}
