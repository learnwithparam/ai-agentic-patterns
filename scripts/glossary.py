"""Every new word is defined once, in plain words, and used where it is linked.

G1 a linked word exists. G2 every word is linked by some page. G3 no word twice.
G4 a meaning is at most 2 short plain sentences. G5 a page links 2 to 5 words.
G6 a linked word appears in the page's own text.
G7 a glossary word used in the page's own text is linked there, in the word table or in a sentence.
"""

import re

from common import GLOSSARY, name, page_path, section, split_fences
from page_shape import PICTURE
from plain_english import reading_grade, sentences_of

MOST_WORDS = 5
LINK = re.compile(r"\]\(\.\./glossary\.md#(c-[a-z0-9-]+)\)")
ENTRY = re.compile(r'<a id="(c-[a-z0-9-]+)"></a>\s*\n\*\*([^*]+?)\.\*\*\s*([^\n]+)')


def term_text(page: str) -> str:
    """The sentences a learner reads, lowercase, with no code, headings, tables or links."""
    kept = [
        line for line, code in split_fences(page)
        if not code and not re.match(r"\s*(#|\||>|!\[|<!--)", line)
    ]
    text = re.sub(r"<!--.*?-->", "", "\n".join(kept), flags=re.S)
    text = re.sub(r"`[^`\n]*`", "", text)
    return re.sub(r"\[[^\]]*\]\([^)]*\)", "", text).lower()


def mentions(text: str, word: str) -> bool:
    return bool(re.search(rf"\b{re.escape(word.lower())}s?\b", text))


def linked_anywhere(page: str) -> set[str]:
    return set(LINK.findall("\n".join(text for text, code in split_fences(page) if not code)))


def unlinked(page: str, words: dict[str, str]) -> list[str]:
    """Glossary words the page uses in a sentence and never links, longest first.

    A linked phrase covers its own words, so a linked "context window" does not need "window".
    """
    linked = linked_anywhere(page)
    spoken = term_text(page)
    for anchor in sorted(linked & set(words), key=lambda a: -len(words[a])):
        spoken = re.sub(rf"\b{re.escape(words[anchor].lower())}s?\b", " ", spoken)
    found = [a for a, word in words.items() if a not in linked and mentions(spoken, word)]
    return sorted(found, key=lambda a: -len(words[a]))


def meaning_problems(word: str, meaning: str) -> list[str]:
    sentences = sentences_of(meaning)
    found = []
    if len(sentences) > 2:
        found.append(f'G4 "{word}": over 2 sentences')
    if any(len(s.split()) > 18 for s in sentences):
        found.append(f'G4 "{word}": a sentence is over 18 words')
    if reading_grade(sentences) > 6:
        found.append(f'G4 "{word}": grade {reading_grade(sentences):.1f}, above 6')
    if re.search("[;—]", meaning):
        found.append(f'G4 "{word}": no semicolons or em dashes')
    return found


def problems(entries, whole: bool = True) -> list[str]:
    concepts = ENTRY.findall(GLOSSARY.read_text()) if GLOSSARY.exists() else []
    words = {anchor: word for anchor, word, _ in concepts}
    found, seen, used = [], set(), set()
    for anchor, word, meaning in concepts:
        if word.lower() in seen or [a for a, *_ in concepts].count(anchor) > 1:
            found.append(f'G3 "{word}" is defined twice')
        seen.add(word.lower())
        found += meaning_problems(word, meaning.strip())
    for entry in entries:
        path = page_path(entry)
        if not path.exists():
            continue
        page = path.read_text()
        listed = "\n".join(
            line for line in section(page, PICTURE).split("\n") if "glossary.md#" in line
        )
        links = re.findall(r"glossary\.md#(c-[a-z0-9-]+)\)", listed)
        if not 2 <= len(set(links)) <= MOST_WORDS or len(set(links)) != len(links):
            found.append(
                f"G5 {name(path)}: link 2 to {MOST_WORDS} different words, found {len(links)}"
            )
        own = page.replace(listed, "") if listed else page
        own = re.sub(r"```.*?```", "", own, flags=re.S).lower()
        used |= linked_anywhere(page)
        found += [
            f'G7 {name(path)}: "{words[a]}" is used but not linked' for a in unlinked(page, words)
        ]
        for anchor in links:
            used.add(anchor)
            if anchor not in words:
                found.append(f'G1 {name(path)}: "{anchor}" is not in the glossary')
            elif words[anchor].lower() not in own:
                found.append(f'G6 {name(path)}: "{words[anchor]}" is linked but never used')
    if whole:
        found += [f'G2 "{words[a]}" is defined but never linked' for a in words if a not in used]
    return found
