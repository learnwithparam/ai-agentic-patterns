"""Every new word is defined once, in plain words, and used where it is linked.

G1 a linked word exists. G2 every word is linked by some page. G3 no word twice.
G4 a meaning is at most 2 short plain sentences. G5 a page links 2 to 5 words.
G6 a linked word appears in the page's own text.
"""

import re

from common import GLOSSARY, name, page_path, section
from plain_english import reading_grade, sentences_of

ENTRY = re.compile(r'<a id="(c-[a-z0-9-]+)"></a>\s*\n\*\*([^*]+?)\.\*\*\s*([^\n]+)')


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
        listed = section(page, "### Concepts")
        links = re.findall(r"glossary\.md#(c-[a-z0-9-]+)\)", listed)
        if not 2 <= len(set(links)) <= 5 or len(set(links)) != len(links):
            found.append(f"G5 {name(path)}: link 2 to 5 different words, found {len(links)}")
        own = page.replace(listed, "") if listed else page
        own = re.sub(r"```.*?```", "", own, flags=re.S).lower()
        for anchor in links:
            used.add(anchor)
            if anchor not in words:
                found.append(f'G1 {name(path)}: "{anchor}" is not in the glossary')
            elif words[anchor].lower() not in own:
                found.append(f'G6 {name(path)}: "{words[anchor]}" is linked but never used')
    if whole:
        found += [f'G2 "{words[a]}" is defined but never linked' for a in words if a not in used]
    return found
