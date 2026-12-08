// Learner-page clarity gate (docs/CLARITY.md rules 1 and 5); run from a workshop root, exits 1 on a problem.
// Teach holds the source: workshop copies of this file and plain-english.mjs must match byte for byte
// (scripts/check-learner-copies.mjs). Scope and skipped folders are in inScope; meaning is left to a reader.

import { createHash } from "node:crypto";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { w1Grade } from "./plain-english.mjs";

export const LONGEST_SENTENCE = 25;
export const LONGEST_PARAGRAPH = 5;

const SKIPPED = new Set([
  "node_modules",
  ".git",
  "wrong",
  "research",
  "solution",
  "fixtures",
  "recordings",
  ".venv",
  "case-studies",
  "evidence",
]);

// Lines that end a paragraph without being prose: headings, tables, HTML and images.
const BREAK_PREFIXES = ["#", "|", "<", "!["];
const LIST_ITEM = /^(\d+\.|-|\*)\s+/;
const MINUTES = /\b\d+\s*(minutes?|mins?)\b/i;

const PROSE_RULES = [
  { pattern: /—/, message: "em dash: use a full stop or a comma" },
  { pattern: /;\s/, message: "semicolon: use a full stop or a comma" },
  {
    pattern: MINUTES,
    message: "exact minutes: say what the step does, not how long it takes",
  },
];

export function inScope(rel) {
  if (rel.split("/").some((part) => SKIPPED.has(part))) return false;
  if (rel === "README.md" || rel.startsWith("00-") || rel.startsWith("docs/learner/")) return rel.endsWith(".md");
  if (rel.startsWith("parts/")) {
    return rel.endsWith("README.md") || rel.endsWith("troubleshooting.md");
  }
  return false;
}

export function learnerPages(root, dir = root, out = []) {
  for (const name of readdirSync(dir).sort()) {
    if (SKIPPED.has(name)) continue;
    const full = join(dir, name);
    if (statSync(full).isDirectory()) {
      learnerPages(root, full, out);
    } else if (name.endsWith(".md")) {
      const rel = relative(root, full);
      if (inScope(rel)) out.push(rel);
    }
  }
  return out;
}

function isBreakLine(line) {
  // Expect lines are checked by verify, and their wording is kept exactly, so they are not prose.
  if (!line || line.startsWith("Expect:")) return true;
  return BREAK_PREFIXES.some((prefix) => line.startsWith(prefix));
}

// Inline code becomes the word "code", so a command counts as one word.
function proseOf(line) {
  return line.replace(/`[^`]*`/g, "code").replace(LIST_ITEM, "");
}

// Prose lines of a page, grouped into paragraphs. Code blocks, headings, tables, images and
// HTML are dropped.
export function paragraphsOf(text) {
  const withoutCode = text.replace(/```[\s\S]*?```/g, "");
  const paragraphs = [];
  let current = [];
  const flush = () => {
    if (current.length) paragraphs.push(current.join(" "));
    current = [];
  };
  for (const raw of withoutCode.split("\n")) {
    const line = raw.trim();
    if (isBreakLine(line)) {
      flush();
      continue;
    }
    // A list item is its own paragraph. Other lines wrapped in the source belong to one paragraph.
    if (LIST_ITEM.test(line)) flush();
    current.push(proseOf(line));
  }
  flush();
  return paragraphs;
}

export function sentencesOf(paragraph) {
  return paragraph.split(/(?<=[.!?])\s+/).filter((sentence) => sentence.trim() !== "");
}

function sentenceProblems(sentence) {
  const words = sentence.split(/\s+/).length;
  if (words <= LONGEST_SENTENCE) return [];
  const preview = sentence.slice(0, 70);
  return [`sentence has ${words} words; keep it to ${LONGEST_SENTENCE} or fewer: "${preview}..."`];
}

function paragraphProblems(paragraph) {
  const sentences = sentencesOf(paragraph);
  const problems = [];
  if (sentences.length > LONGEST_PARAGRAPH) {
    problems.push(
      `paragraph has ${sentences.length} sentences; ` + `keep it to ${LONGEST_PARAGRAPH} or fewer`,
    );
  }
  for (const sentence of sentences) {
    problems.push(...sentenceProblems(sentence));
  }
  for (const rule of PROSE_RULES) {
    if (rule.pattern.test(paragraph)) problems.push(rule.message);
  }
  return problems;
}

const IMAGE = /^!\[[^\]]*\]\([^)]+\)\s*$/;
const CAPTION = /^> \*\*Shows:\*\* .+/;
const LONGEST_CAPTION_SENTENCE = 20;

// Layout a learner can follow: one page title, no skipped heading level, and a quoted caption
// under every picture so a caption never reads as part of the text.
export function layoutProblems(text) {
  const lines = text.replace(/```[\s\S]*?```/g, (block) => block.replace(/[^\n]/g, "")).split("\n");
  const problems = [];
  let previous = 0;
  let titles = 0;
  lines.forEach((line, i) => {
    const heading = /^(#{1,6}) \S/.exec(line);
    if (heading) {
      const level = heading[1].length;
      if (level === 1) titles += 1;
      if (previous && level > previous + 1) problems.push(`heading "${line.slice(0, 50)}" skips a level; go one level at a time`);
      previous = level;
    }
    if (IMAGE.test(line)) {
      const next = lines.slice(i + 1).find((each) => each.trim() !== "");
      if (!next || !CAPTION.test(next)) {
        problems.push(`picture "${line.slice(0, 60)}" has no caption; add the line "> **Shows:** what the picture shows."`);
      } else {
        for (const sentence of sentencesOf(next.replace(/^> \*\*Shows:\*\* /, ""))) {
          if (sentence.split(/\s+/).length > LONGEST_CAPTION_SENTENCE || (sentence.match(/,/g) ?? []).length >= 3) {
            problems.push(`caption sentence is too long or has too many commas: "${sentence.slice(0, 60)}"`);
          }
        }
      }
    }
  });
  if (titles > 1) problems.push(`${titles} page titles; a page has one # title`);
  return problems;
}

// A workshop lesson page under docs/learner has five parts, in this order. The headings carry the
// number so a learner can say "part 3" and mean the same thing as the author.
export const PARTS = ["1. Hook & Goal", "2. Picture & Mental Model", "3. Hands-On Steps", "4. Code Pointer", "5. Self-Check"];
export const HOOK_HEADING = `## ${PARTS[0]}`;

function sectionsOf(text) {
  const out = {};
  let current = null;
  let fenced = false;
  for (const line of text.split("\n")) {
    if (line.startsWith("```")) fenced = !fenced;
    const heading = !fenced && /^## (.+)$/.exec(line);
    if (heading) {
      current = heading[1].trim();
      out[current] = [];
    } else if (current) out[current].push(line);
  }
  return out;
}

export function shapeProblems(text) {
  const sections = sectionsOf(text);
  const found = Object.keys(sections);
  const problems = [];
  if (found.join("|") !== PARTS.join("|")) {
    problems.push(`the ## headings are "${found.join('", "')}"; a lesson page has exactly "${PARTS.join('", "')}", in that order`);
    return problems;
  }
  const body = (part) => sections[part].join("\n");
  const hook = body(PARTS[0]);
  if (!/\*\*The problem:\*\*/.test(hook)) problems.push('part 1 needs a line that starts "**The problem:**" with the real fault a learner hits without this step');
  if (!/\*\*Your goal:\*\*/.test(hook)) problems.push('part 1 needs a line that starts "**Your goal:**" with what the learner finishes with');
  const picture = body(PARTS[1]);
  if (!/^!\[[^\]]*\]\([^)]+\)/m.test(picture) && !/```mermaid/.test(picture)) problems.push("part 2 needs one picture or diagram, with its caption under it");
  if (!/^\|.*\|\s*$/m.test(picture) || !/^\|[\s:|-]+\|\s*$/m.test(picture)) problems.push("part 2 needs a table that says what each piece shows and why a learner checks it");
  const steps = body(PARTS[2]).split(/^### /m).slice(1);
  if (steps.length === 0) problems.push('part 3 needs at least one "### Step N: ..." heading');
  for (const step of steps) {
    const title = step.split("\n")[0].trim();
    if (!/^Step \d+: \S/.test(title)) problems.push(`step heading "### ${title.slice(0, 40)}" must read "### Step N: what you do"`);
    if (!/\*\*Expect:\*\*/.test(step) && !/^Expect:/m.test(step)) problems.push(`step "${title.slice(0, 40)}" has no Expect line`);
    if (!/\*\*Fix if stuck:\*\*/.test(step)) problems.push(`step "${title.slice(0, 40)}" has no "**Fix if stuck:**" line`);
  }
  if (!/`[^`]+`/.test(body(PARTS[3]))) problems.push("part 4 names the one or two files where this lives, in backticks");
  const check = body(PARTS[4]);
  if (!/\*\*Question:\*\*/.test(check)) problems.push('part 5 needs a "**Question:**" line');
  if (!/\*\*Answer:\*\*/.test(check)) problems.push('part 5 needs an "**Answer:**" line right under the question');
  return problems;
}

// The problems in one page's text, as plain messages.
export function pageProblems(text) {
  return [...w1Grade(text), ...layoutProblems(text), ...paragraphsOf(text).flatMap(paragraphProblems)];
}

// ---- The easy-English ledger -------------------------------------------------------------------------
// The judge (easy-english-judge.mjs) is paid, so the gate cannot call it. Instead the judge writes every
// sentence it called easy into a ledger, and the gate fails any sentence that is not in it. An edited
// sentence has a new hash, so it must be judged again before the gate passes. The gate stays offline.

export const LEDGER_FILE = ".easy-english.json";
const LABELS = /^(Fix if stuck|The problem|Your goal|Question|Answer|Next|Results|Expect|Shows|Why)\s*:\s*/;
const SKIP_LINE = /^(#|\||<|!\[|Course:|Pinned to:|Layout:|Step through |[\w./-]+\.\w+$)/;
// A file note in the Code Pointer: a path, a dash, then what it does.
const FILE_NOTE = /^([`]?[\w@.-]+(\/[\w@.[\]-]+)+[`]?|[`][\w./-]+\.\w+[`]|[\w-]+\.\w{1,4})\s+[-–:]\s+(.+)$/;

export function sentenceHash(sentence) {
  return createHash("sha1").update(sentence.replace(/\s+/g, " ").trim()).digest("hex").slice(0, 12);
}

function cleanLine(line) {
  return line.replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").replace(/[`*]/g, "");
}

// The words a page defines for its reader: bold terms that start a line, and the New words list.
function definedTerms(markdown) {
  const terms = new Set();
  let inWords = false;
  for (const raw of markdown.replace(/```[\s\S]*?```/g, "").split("\n")) {
    const line = raw.trim();
    const heading = /^#{1,6}\s+(.+)$/.exec(line);
    if (heading) inWords = /new words|words used|glossary/i.test(heading[1]);
    const bold = /^(?:[-*]\s+)?\*\*([^*]{2,40}?)\*\*[.:]?\s+\S/.exec(line);
    if (bold && !LABELS.test(`${bold[1]}:`)) terms.add(bold[1].replace(/[.:]$/, "").toLowerCase());
    else if (inWords) {
      const word = /^[-*]\s+\**([^*:–-]{2,40}?)\**\s*[-–:.]\s+\S/.exec(line);
      if (word) terms.add(word[1].trim().toLowerCase());
    }
  }
  return [...terms];
}

// What a reader sees, one item per sentence: { sentence, kind, section }. kind is "prose", "caption" (a picture
// caption) or "note" (a file note), and the last two may be a short plain phrase. Soft-wrapped lines are joined
// into one paragraph first, so a sentence is never cut at a line end. Code blocks, headings, tables, images,
// Expect lines and bare labels are not read. The words after a label ("Fix if stuck:") are.
export function readableItems(markdown) {
  const items = [];
  const terms = definedTerms(markdown);
  let title = "";
  let section = "";
  let paragraph = [];
  const flush = (kind = "prose") => {
    if (paragraph.length === 0) return;
    const text = paragraph.join(" ").replace(/\s+/g, " ").trim();
    paragraph = [];
    for (const sentence of sentencesOf(text.replace(LABELS, ""))) {
      if (/[A-Za-z]{2}/.test(sentence)) items.push({ sentence: sentence.trim(), kind, section });
    }
  };
  for (const raw of markdown.replace(/```[\s\S]*?```/g, "").split("\n")) {
    const line = raw.trim();
    const heading = /^(#{1,6})\s+(.+)$/.exec(line);
    if (heading) {
      flush();
      if (heading[1].length === 1) title = cleanLine(heading[2]);
      else section = cleanLine(heading[2]);
      continue;
    }
    if (!line || SKIP_LINE.test(line) || /^\**Expect:/.test(line)) {
      flush();
      continue;
    }
    const caption = /^>\s*\*\*Shows:\*\*\s*(.+)$/.exec(line);
    if (caption) {
      flush();
      paragraph.push(cleanLine(caption[1]));
      flush("caption");
      continue;
    }
    const body = line.replace(/^>\s*/, "");
    const isItem = LIST_ITEM.test(body);
    const note = FILE_NOTE.exec(body.replace(LIST_ITEM, "").replace(/\*\*/g, ""));
    if (isItem || note) flush();
    if (note) {
      paragraph.push(cleanLine(note[3]));
      flush("note");
      continue;
    }
    paragraph.push(cleanLine(body.replace(LIST_ITEM, "").replace(/^\*\*[^*]{2,40}?[.:]\*\*\s+/, "")));
  }
  flush();
  return items.map((item) => ({ ...item, title, terms }));
}

export function readableSentences(markdown) {
  return readableItems(markdown).map((item) => item.sentence);
}

export function readLedger(root) {
  try {
    return JSON.parse(readFileSync(join(root, LEDGER_FILE), "utf8"));
  } catch {
    return null;
  }
}

// A page sentence with no easy entry in the ledger. A repo with no ledger yet is not held to this.
export function ledgerProblems(text, ledger) {
  if (!ledger) return [];
  const easy = ledger.easy ?? {};
  const missing = readableSentences(text).filter((sentence) => !easy[sentenceHash(sentence)]);
  if (missing.length === 0) return [];
  const shown = missing.slice(0, 3).map((sentence) => `"${sentence.slice(0, 60)}"`).join(", ");
  return [`${missing.length} sentence(s) not judged easy yet, such as ${shown}; run: node scripts/easy-english-judge.mjs --write <this page>`];
}

// A repo moves to the five-part layout page by page. Once one lesson page has the first heading, every
// lesson page must have all five, so a half-moved repo fails instead of passing quietly.
export function run(root) {
  const failures = [];
  const ledger = readLedger(root);
  const pages = learnerPages(root).map((rel) => ({ rel, text: readFileSync(join(root, rel), "utf8") }));
  const lessons = pages.filter(({ rel }) => /^docs\/learner\/[^/]+\.md$/.test(rel));
  const fiveParts = lessons.some(({ text }) => text.includes(HOOK_HEADING));
  for (const { rel, text } of pages) {
    const problems = [...pageProblems(text), ...ledgerProblems(text, ledger), ...(fiveParts && lessons.some((l) => l.rel === rel) ? shapeProblems(text) : [])];
    for (const problem of problems) failures.push(`${rel}: ${problem}`);
  }
  return failures;
}

function report(failures) {
  console.log("Learner pages are not clear enough yet:");
  for (const failure of failures) console.log(`  ${failure}`);
  console.log(
    `${failures.length} problem(s). Fix the words, ` +
      "keep every code block, Expect line and token the same.",
  );
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const failures = run(process.cwd());
  if (failures.length > 0) {
    report(failures);
    process.exit(1);
  }
  console.log(
    "Learner pages pass: grade 6 or below, every sentence 25 words or fewer, " +
      "every paragraph 5 sentences or fewer.",
  );
}
