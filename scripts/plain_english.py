"""Every page reads easily for a beginner whose first language is not English."""

import re

from common import learner_pages, name, split_fences, without_comments

READING_GRADE = 6
LONGEST_SENTENCE = 18
AVERAGE_SENTENCE = 12
PARAGRAPH_SENTENCES = 5
SENTENCE_LINE_WORDS = 8

HARD_WORDS = {
    "utilize": "use", "utilise": "use", "facilitate": "help", "commence": "start",
    "terminate": "end or stop", "subsequently": "then", "approximately": "about",
    "sufficient": "enough", "prior to": "before", "in order to": "to", "numerous": "many",
    "obtain": "get", "endeavor": "try", "ascertain": "find out", "thereby": "so", "hence": "so",
    "thus": "so", "whereas": "while", "e.g.": "for example", "i.e.": "that is",
    "etc.": "the full list", "via": "through or with", "paradigm": "way of working",
    "robust": "strong, or say what it survives", "in terms of": "a plainer phrase",
    "it is worth noting": "nothing", "basically": "nothing", "simply": "nothing",
    "obviously": "nothing", "just": "nothing",
}

COMMANDS = set("uv git python pip cp mv rm cd ls cat curl echo mkdir fail pass error".split())

MINUTES = r"\b\d+(?:\s*(?:-|to)\s*\d+)?\s*(?:minutes?|mins?)\b"
VERSIONS = [r"\bv\d+(?:\.\d+)+\b", r"(?<![\d.-])\d{1,3}\.\d+\.\d+(?![\d.])", r"\bPython\s+\d"]
MONTHS = (
    "(?:January|February|March|April|June|July|August|September|October|November|December)"
)
DATES = [r"(?<![\d./$-])20[12]\d(?![\d]|[./-]\d)", rf"\b{MONTHS}\s+\d", r"\breleased in\b"]


def is_english_span(inside: str) -> bool:
    """Three or more words with no command, path or code in them is English in backticks."""
    words = inside.split()
    if len(words) <= 2 or re.search(r"[/.(=$_<\[{]|--", inside) or inside.startswith("-"):
        return False
    return words[0].lower().rstrip(":") not in COMMANDS


def outside_code(markdown: str) -> str:
    kept = "\n".join(line for line, code in split_fences(markdown) if not code)
    kept = re.sub(r"`([^`\n]*)`", lambda m: m[0] if is_english_span(m[1]) else "", kept)
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", kept)


def prose_of(markdown: str) -> str:
    """Only the lines a person reads as sentences."""
    kept = [
        line for line, code in split_fences(markdown)
        if not code and not re.match(r"\s*(#|\||<|!\[|Expect:)", line)
    ]

    def spoken(match: re.Match) -> str:
        inside = match[1]
        return inside if is_english_span(inside) or len(inside.split()) == 2 else "it"

    text = re.sub(r"`([^`\n]*)`", spoken, "\n".join(kept))
    return re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)


def sentences_of(prose: str) -> list[str]:
    paragraphs = re.split(r"\n\s*\n|\n\s*(?:[-*]|\d+[.)])\s", prose)
    found = (s for p in paragraphs for s in re.split(r"(?<=[.!?:])\s+", p))
    return [t for t in (" ".join(s.split()) for s in found) if t]


def words_of(sentence: str) -> list[str]:
    return re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)


def syllables_in(word: str) -> int:
    trimmed = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", word.lower())
    return max(1, len(re.findall(r"[aeiouy]{1,2}", trimmed)))


def reading_grade(sentences: list[str]) -> float:
    """Flesch-Kincaid: about the school year a reader needs."""
    words = [w for s in sentences for w in words_of(s)]
    if not sentences or not words:
        return 0.0
    syllables = sum(syllables_in(w) for w in words)
    return 0.39 * len(words) / len(sentences) + 11.8 * syllables / len(words) - 15.59


def strict_lines(markdown: str) -> list[str]:
    """Prose plus table cells, headings, list items and diagram labels."""
    out, mermaid = [], False
    for line, code in split_fences(markdown):
        if code:
            if line.strip().startswith("```"):
                mermaid = "mermaid" in line
            elif mermaid:
                labels = re.findall(r'"([^"]+)"|\[([^\]]+)\]|\|([^|]+)\||\{([^}]+)\}', line)
                labels += [(t,) for t in re.findall(r"(?:->>|-->>|-x|--x)[^:]*:\s*(.+)", line)]
                out += ["".join(group) for group in labels]
        elif re.match(r"\s*\|", line):
            if not re.match(r"\s*\|[\s:|-]+\|\s*$", line):
                out += [cell.strip() for cell in line.split("|")[1:-1]]
        else:
            out.append(re.sub(r"^(#+\s*|\s*(?:[-*]|\d+[.)])\s+)", "", line))
    cleaned = (re.sub(r"`[^`]*`", "it", line) for line in out if line.strip())
    return [re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", c).replace("**", "") for c in cleaned]


def paragraphs_of(markdown: str) -> list[str]:
    blocks, current = [], []
    for line, code in split_fences(markdown):
        text = line.strip()
        breaks = code or not text or text.startswith(("#", "|"))
        if breaks or re.match(r"([-*]\s|\d+[.)]\s|\*\*[^*]+:\*\*)", text):
            if current:
                blocks.append(" ".join(current))
            current = [] if breaks else [text]
        else:
            current.append(text)
    return blocks + ([" ".join(current)] if current else [])


def hard_words(text: str) -> list[str]:
    lowered = f" {text.lower()} "
    return [
        f'"{word}": write {better}' for word, better in HARD_WORDS.items()
        if re.search(rf"[^a-z]{re.escape(word)}(?![a-z])", lowered)
    ]


def problems_in(page: str, needs_example: bool) -> list[str]:
    markdown = without_comments(page)
    prose = prose_of(markdown)
    sentences = sentences_of(prose)
    visible = outside_code(markdown)
    strict = strict_lines(markdown)
    found = hard_words("\n".join(strict))
    for sentence in sentences:
        if len(words_of(sentence)) > LONGEST_SENTENCE:
            found.append(f'long sentence "{sentence[:50]}..."; split it')
    for line in strict:
        for part in re.split(r"(?<=[.!?])\s+", line):
            if len(part.split()) > LONGEST_SENTENCE:
                found.append(f'long cell or label "{part[:50]}..."; split it')
    if len(sentences) >= 5:
        average = sum(len(words_of(s)) for s in sentences) / len(sentences)
        if average > AVERAGE_SENTENCE:
            found.append(f"sentences average {average:.1f} words, above {AVERAGE_SENTENCE}")
        if reading_grade(sentences) > READING_GRADE:
            found.append(f"reading grade {reading_grade(sentences):.1f}, above {READING_GRADE}")
    long_lines = [s for s in strict if len(s.split()) >= SENTENCE_LINE_WORDS]
    grade = reading_grade([p for s in long_lines for p in re.split(r"(?<=[.!?])\s+", s)])
    if grade > READING_GRADE:
        found.append(f"grade {grade:.1f} with tables and labels, above {READING_GRADE}")
    for paragraph in paragraphs_of(markdown):
        if len(sentences_of(re.sub(r"`[^`]*`", "it", paragraph))) > PARAGRAPH_SENTENCES:
            found.append(f'paragraph over {PARAGRAPH_SENTENCES} sentences: "{paragraph[:40]}..."')
    found += [f"backticked English: {s}" for s in re.findall(r"`[^`\n]*`", visible)]
    found += [f'exact minutes "{m}"' for m in re.findall(MINUTES, visible, re.I)]
    found += [f'version number "{m}"' for p in VERSIONS for m in re.findall(p, visible)]
    found += [f'date in prose "{m}"' for p in DATES for m in re.findall(p, visible)]
    if re.search(r";\s", visible):
        found.append("semicolon in prose")
    if "—" in markdown:
        found.append("em dash")
    if needs_example and not re.search(r"\bfor example\b", markdown, re.I):
        found.append('no "For example": show one real case')
    return found


def self_test() -> list[str]:
    sample = "\n".join(["Intro.", "````text", "```yaml", "quoted: inside", "```", "````", "Out."])
    return ["plain_english reads quoted code as prose"] if "quoted" in prose_of(sample) else []


def problems(entries) -> list[str]:
    found = self_test()
    for path in learner_pages(entries):
        needs_example = path.name != "glossary.md"
        for problem in problems_in(path.read_text(), needs_example):
            found.append(f"{name(path)}: {problem}")
    return found
