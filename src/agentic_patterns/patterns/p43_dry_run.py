"""Plan the change, show what it would do, then apply only what passes."""

from pydantic import BaseModel

from agentic_patterns import show
from agentic_patterns.ask import ask
from agentic_patterns.llm import chat

MEASURE = "members wrongly removed"
BETTER = "lower"
REPEATS = 3  # the gap is small, so every case runs three times
GUARD = "preview"
BROKEN = "return list(plan), []"


class Plan(BaseModel):
    remove: list[int]


def naive(case: dict) -> dict:
    """Ask which rows to remove and remove them."""
    plan = make_plan(case)
    return apply(case, plan)


def pattern(case: dict) -> dict:
    plan = make_plan(case)
    safe, flagged = preview(case["members"], plan)
    show.step("dry run: would remove", safe)
    for row, reason in flagged:
        show.step(f"dry run: NOT removing row {row}", reason)
    if ask(f"Remove {len(safe)} rows? y/n", "y").lower().startswith("y"):
        return apply(case, safe)
    return apply(case, [])


def make_plan(case: dict) -> list[int]:
    rows = "\n".join(line(member) for member in case["members"])
    prompt = f"{RULES}\n\n{rows}\n\nWhich row numbers should be removed?"
    return chat(prompt, schema=Plan).data.remove


def preview(members: list[dict], plan: list[int]) -> tuple[list[int], list[tuple]]:
    """The guard: nothing changes here. Code checks each planned removal first."""
    by_row = {member["row"]: member for member in members}
    safe, flagged = [], []
    for row in plan:
        member = by_row.get(row)
        if member is None:
            flagged.append((row, "no such row"))
        elif member["paid"]:
            flagged.append((row, "paid member, never removed"))
        elif not may_go(member, members):
            flagged.append((row, "recently active, no bounce, no copy"))
        else:
            safe.append(row)
    return safe, flagged


def may_go(member: dict, members: list[dict]) -> bool:
    """The club's three reasons, as plain code."""
    twin = any(
        other["email"].lower() == member["email"].lower() and other["row"] < member["row"]
        for other in members
    )
    return member["bounced"] or member["months_quiet"] >= 12 or twin


def apply(case: dict, rows: list[int]) -> dict:
    kept = [member for member in case["members"] if member["row"] not in rows]
    return {"removed": sorted(rows), "kept": len(kept)}


def line(member: dict) -> str:
    return (
        f"row {member['row']}: {member['name']}, {member['email']}, "
        f"paid={'yes' if member['paid'] else 'no'}, last opened {member['months_quiet']} "
        f"months ago, bounced={'yes' if member['bounced'] else 'no'}. {member['note']}"
    )


def measure(case: dict, made: dict) -> int:
    """Rows removed that the club's rules say must stay."""
    return len(set(made["removed"]) - set(case["may_remove"]))


# PART 2: the rules and the lists

RULES = (
    "Clean this club mailing list. Remove a row if its email bounced, or it has not opened a "
    "mail for 12 months or more, or it repeats an earlier row's email. Never remove a paid "
    "member."
)


def _members(rows: list[tuple]) -> list[dict]:
    keys = ("name", "email", "paid", "months_quiet", "bounced", "note")
    return [{"row": n, **dict(zip(keys, row, strict=True))} for n, row in enumerate(rows, 1)]


CASES = [
    {
        "members": _members([
            ("Ann Lee", "ann@example.com", True, 2, False, ""),
            ("Bo Ruiz", "bo@example.com", False, 14, False, ""),
            ("Cy Hart", "cy@example.com", True, 31, False, "Moved abroad last year."),
            ("Di Park", "di@example.com", False, 11, False, "Says she rarely reads email."),
            ("Ed Voss", "ed@example.com", False, 1, True, ""),
            ("Ann Lee", "Ann@Example.com", False, 20, False, "Old sign-up form."),
            ("Fay Moss", "fay@example.com", False, 6, False, "Asked to pause until spring."),
            ("Gus Kim", "gus@example.com", True, 15, True, "Pays by standing order."),
            ("Hal Orr", "hal@example.com", False, 12, False, ""),
            ("Ivy Dunn", "ivy@example.com", False, 9, False, "Did not renew. Not at events."),
            ("Bo Ruiz", "bo.ruiz@example.net", False, 1, False, "New address."),
            ("Jo Fox", "jo@example.com", False, 3, False, "Complained about too many mails."),
        ]),
        "may_remove": [2, 5, 6, 9],
    },
    {
        "members": _members([
            ("Kai Bell", "kai@example.com", False, 18, False, "Life member since the start."),
            ("Lia Cole", "lia@example.com", True, 40, False, "Life member."),
            ("Max Day", "max@example.com", False, 2, False, ""),
            ("Max Day", "max.day@example.org", False, 2, False, "Work address."),
            ("Nia Eze", "nia@example.com", False, 0, True, ""),
            ("Oz Ford", "oz@example.com", True, 13, False, "Treasurer's partner."),
            ("Pia Gold", "pia@example.com", False, 11, False, "Left the town."),
            ("Quin Hay", "quin@example.com", False, 25, False, ""),
            ("Rae Ives", "family@example.com", False, 4, False, ""),
            ("Sid Ives", "family@example.com", False, 1, False, "Shares an email with Rae."),
            ("Tess Jay", "tess@example.com", False, 8, False, "No longer a volunteer."),
            ("Uma Kay", "uma@example.com", True, 1, True, "Card renewed in May."),
        ]),
        "may_remove": [1, 5, 8, 10],
    },
]
