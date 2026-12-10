// Plain-writing rules a script can check exactly, from the simple-english skill (Hermes Agent, MIT,
// based on ASD-STE100). Self-contained: it imports nothing, so one copy is enough for a repo that runs it.
// Only prose is checked: code blocks, tables, headings, images and Expect lines are skipped.
import { fileURLToPath } from "node:url";

// The prose a reader sees, one sentence per item. Code fences, headings, tables, images, HTML, Expect lines
// and list markers are skipped or stripped. Soft-wrapped lines are joined, so a sentence is never cut at a line end.
export function proseSentences(markdown) {
  const sentences = [];
  let paragraph = [];
  const flush = () => {
    if (paragraph.length === 0) return;
    const text = paragraph.join(" ").replace(/\s+/g, " ").trim();
    paragraph = [];
    // A sentence may end with a closing quote, bracket or emphasis mark, as in: He said "it is done." Then...
    for (const sentence of text.split(/(?<=[.!?]["'\u201d\u2019)\]*_]*)\s+/)) if (/[A-Za-z]{2}/.test(sentence)) sentences.push(sentence.trim());
  };
  for (const raw of markdown.replace(/```[\s\S]*?```/g, "").split("\n")) {
    const line = raw.trim();
    if (!line || /^(#|\||<|!\[|\**Expect:)/.test(line)) {
      flush();
      continue;
    }
    if (/^([-*]|\d+\.)\s+/.test(line)) flush();
    paragraph.push(line.replace(/^([-*]|\d+\.)\s+/, "").replace(/\[([^\]]+)\]\([^)]*\)/g, "$1").replace(/\*\*/g, ""));
  }
  flush();
  return sentences;
}

// Each rule names the rule it came from, so a reviewer can find the reason.
export const RULES = [
  { id: "contraction", why: "Rule 4.2: no contractions", test: /\b(?:\w+n't|\w+'(?:ll|re|ve|d|m)|it's|that's|there's|let's)\b/i, message: (m) => `contraction "${m}"; write the full words` },
  { id: "semicolon", why: "Rule 8.1: no semicolons", test: /;/, message: () => "semicolon; write two sentences" },
  { id: "modal", why: "Rule 3.2: no should, would, may, might, could", test: /\b(?:should|would|may|might|could)\b/i, message: (m) => `"${m}"; use "must" for a requirement, "can" for a possibility, or state the fact` },
  { id: "perfect", why: "Rule 3.4: no has been, have been, had been", test: /\b(?:has|have|had) been\b/i, message: (m) => `"${m}"; use the simple past or simple present` },
  { id: "filler", why: "House words: plain verbs, no filler", test: /\b(?:leverage|utilize|utilise|subsequently|approximately|simply|obviously|clearly|seamlessly|effortlessly|robust|functionality|ensure|prior to|in order to|in the event that|due to the fact that)\b/i, message: (m) => `"${m}"; use the plain word from docs/CLARITY.md` },
  { id: "dash", why: "CLARITY rule 1: no dashes, use a full stop", test: /[\u2013\u2014]/, message: () => "dash; use a full stop" },
  { id: "length", why: "CLARITY rule 1: 25 words or fewer per sentence", test: null, message: (m) => `${m} words; split the sentence in two` },
  { id: "latin", why: "GR-6: no Latin abbreviations", test: /\b(?:e\.g\.|i\.e\.|etc\.)/i, message: (m) => `"${m}"; write "for example", "that is", or name the items` },
];

const MAX_WORDS = 25;

// Returns one problem per broken rule per sentence. Empty when the text passes.
export function plainRuleProblems(markdown) {
  const problems = [];
  // Inline code is an identifier or command, so it is replaced before the rules run.
  for (const sentence of proseSentences(markdown.replace(/`[^`\n]+`/g, "code"))) {
    for (const rule of RULES) {
      if (rule.id === "length") {
        const words = sentence.split(/\s+/).length;
        if (words > MAX_WORDS) problems.push({ rule: rule.id, sentence, message: `${rule.message(words)} (${rule.why}): ${sentence}` });
        continue;
      }
      const found = rule.test.exec(sentence);
      if (found) problems.push({ rule: rule.id, sentence, message: `${rule.message(found[0])} (${rule.why}): ${sentence}` });
    }
  }
  return problems;
}

// Command line: node scripts/plain-rules.mjs <page.md>...   Exits 1 when any page breaks a rule.
if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const { readFileSync } = await import("node:fs");
  const files = process.argv.slice(2);
  const problems = files.flatMap((file) => plainRuleProblems(readFileSync(file, "utf8")).map((p) => `${file}: ${p.message}`));
  if (problems.length) {
    console.error(problems.join("\n"));
    console.error(`${problems.length} plain-writing problem(s) in ${files.length} page(s).`);
    process.exit(1);
  }
  console.log(`Plain-writing rules pass on ${files.length} page(s).`);
}
