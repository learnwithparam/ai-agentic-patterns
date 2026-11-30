"""Give each quote to its own helper, and let only a short record come back."""

from pydantic import BaseModel

from agentic_patterns import llm, show
from agentic_patterns.llm import chat, tool, tool_result

MEASURE = "tokens used by all agents"
BETTER = "lower"
GUARD = "short_record"
BROKEN = "return report.model_dump()"
NOTE_LIMIT = 120

MOVER = {"type": "string", "description": "the mover's name"}
RECOMMEND = tool(
    "recommend",
    "Give the final pick. Call this once, at the end.",
    mover=MOVER,
    total={"type": "number", "description": "the full price in pounds, tax included"},
)
LEAD = (
    "You help a person pick a mover. Check every mover on the list, once each, then recommend "
    "the one with the lowest full price for this move. Count every charge that applies, and tax. "
    "Then help with whatever they ask next. Keep each answer short."
)
# The person keeps talking after the pick, as people do.
LATER = (
    "Write a short booking message to that mover.",
    "Give me a packing plan for the week before.",
    "What should I keep with me on the day?",
    "Write a note to my new neighbours about the van.",
    "Who should I tell about my new address?",
    "Sum up your pick and the price for my partner.",
)


class Report(BaseModel):
    working: str
    total: float
    note: str


def naive(case: dict) -> dict:
    """One agent opens every quote into its own history."""
    read = tool("read_quote", "Read a mover's full quote.", mover=MOVER)
    return lead(case, read, lambda name: quote(name))


def pattern(case: dict) -> dict:
    """The agent asks a helper about each quote. The helper starts with a clean history."""
    ask = tool("check_quote", "A helper reads one quote and works out its price.", mover=MOVER)
    return lead(case, ask, lambda name: helper(case["move"], name))


def lead(case: dict, reader: dict, answer) -> dict:
    """The same talk for both. Only what a quote tool returns is different."""
    task = f"The move: {case['move']}\nMovers: {', '.join(QUOTES)}."
    messages = [{"role": "user", "content": task}]
    waiting = list(LATER)
    pick: dict = {}
    start = tokens_so_far()
    for _ in range(30):
        reply = chat(messages=messages, system=LEAD, tools=[reader, RECOMMEND])
        messages.append(reply.message)
        for request in reply.tool_calls:
            if request.name == "recommend":
                pick, result = request.args, "noted"
            else:
                result = answer(request.args["mover"])
            messages.append(tool_result(request, result))
        if reply.tool_calls:
            continue
        if not pick:
            messages.append({"role": "user", "content": "Call recommend with your pick."})
        elif waiting:
            messages.append({"role": "user", "content": waiting.pop(0)})
        else:
            right = pick["mover"] == case["cheapest"]
            return {**pick, "right_pick": right, "all_tokens": tokens_so_far() - start}
    raise RuntimeError("the agent never finished the talk")


def tokens_so_far() -> int:
    """Everything read and written, by the main agent and by every helper."""
    return llm.METER.input_tokens + llm.METER.output_tokens


def quote(mover: str) -> str:
    """The whole document, with the conditions that come stapled to every quote."""
    return f"{QUOTES[mover]}\n\n{CONDITIONS}" if mover in QUOTES else "no such mover"


def helper(move: str, mover: str) -> dict | str:
    """A subagent: its own history, one quote, one narrow job."""
    if mover not in QUOTES:
        return "no such mover"
    report = chat(
        f"The move: {move}\n\nThe quote:\n{quote(mover)}\n\nWork out the full price of this "
        "move in pounds, with every charge that applies, and tax. Show short working, then "
        "the total, then a note under 15 words on anything the person should know.",
        schema=Report,
    ).data
    record = short_record(report)
    show.step(f"helper for {mover} hands back", record)
    return record


def short_record(report: Report) -> dict:
    """The guard: the working stays with the helper, and the note is cut short."""
    return {"full_price_pounds": report.total, "note": report.note[:NOTE_LIMIT]}


def measure(case: dict, made: dict) -> int:
    """Tokens read and written by every agent, as the provider counted them."""
    return made["all_tokens"]


# PART 2: four quotes and three moves

QUOTES = {
    "Swift Haul": """Dear customer, thank you for thinking of Swift Haul. We are a family firm
with a yard on Foundry Road and we have moved homes across the county for two generations.
Our crews wear uniforms, carry photo cards and take their boots off on new carpet.
HOW WE PRICE. A two person crew and van is 340 pounds for a flat, 520 pounds for a house.
Stairs: each flight above the ground floor, at either end, adds 30 pounds.
Distance: the first 10 miles are free, then 2 pounds for every extra mile.
A piano adds 140 pounds. Packing by our team is 110 pounds for a flat, 190 for a house.
Saturday moves add 60 pounds. Boxes can be hired at 1 pound each and are not part of the price.
All figures are before tax. Add tax at 20 percent to the whole bill.
THE SMALL PRINT. Please label fragile items. We cannot carry gas bottles, paint or plants
taller than a door. Cancel with two days notice and you pay nothing. Our cover for damage is
included up to 10,000 pounds. Quotes hold for thirty days. We look forward to hearing.""",
    "Brindle & Sons": """Hello from all of us at Brindle and Sons. You may have seen our green
lorries at the summer show, where we sponsor the tug of war. We have a five star record and a
mascot called Biscuit who does not travel with the crews, we promise.
OUR RATES, tax already included. Flat move 495 pounds. House move 780 pounds.
Stairs are free. Distance is free up to 25 miles, then 3 pounds a mile beyond that.
Piano: 180 pounds. Packing service: 150 pounds for any home.
Weekend moves: no extra charge on Saturday.
Optional extras that you only pay if you ask for them: wardrobe cartons 25 pounds,
storage 40 pounds a week, end of tenancy clean 130 pounds.
GOOD TO KNOW. A deposit of 100 pounds books the date and comes off the final bill.
Please keep keys, passports and medicine with you. Parking permits are your job to arrange.
If the keys to the new home are late, waiting time after the first two hours is billed.""",
    "CityLift": """CityLift. Smart moving for busy people. Book on our site, track the van on
your phone, and rate your crew at the end. We plant a tree for every tenth booking.
PRICING before tax at 20 percent. Base fee 220 pounds for a flat, 390 for a house.
Plus 3 pounds per mile for every mile, from the first mile.
Stairs: ground floor and first floor are free. Each flight above the first, at either end,
costs 45 pounds. Piano: we use a specialist, 210 pounds.
Packing: 95 pounds for a flat, 170 for a house.
Weekend: Saturday and Sunday bookings add 15 percent to the base fee only.
Fuel is included. Congestion charges are passed on at cost, none apply outside the city ring.
TERMS. Payment in full the day before. Our app sends a text when the crew leaves the depot.
Damage claims must be made within seven days with photos. Animals travel with you.""",
    "Old Oak Removals": """Good day. Old Oak Removals has traded from the same barn since the
bypass was built. We still believe in a handshake, a flask of tea and a tidy tail lift.
WHAT IT COSTS. We charge by the home: flat 410 pounds, house 610 pounds, with packing
already included in that price at no extra charge. Tax is not included, add 20 percent.
Distance: free up to 15 miles, then 1 pound 50 a mile after that.
Stairs: 20 pounds for each flight above the ground floor, at either end.
Piano: 160 pounds. Weekend: Saturdays add 90 pounds.
A fuel supplement of 35 pounds applies only to moves over 40 miles.
PLEASE NOTE. We do not dismantle fitted furniture. Mattress covers are free. If it rains we
bring more blankets. Settle up on the day by card or bank transfer. Cancellations inside
two days are charged at half the home price.""",
}

# The same trade conditions are attached to all four quotes.
CONDITIONS = """CONDITIONS OF CARRIAGE (please read, these do not change the prices above).
1. Our duty. We will take reasonable care of your goods from loading until delivery. Where we
use a trusted partner for part of the journey, these conditions still apply to you.
2. Your duty. Be present, or send someone, when we load and unload. Check that nothing is left
behind in lofts, sheds, cupboards or the garden. Secure appliances before we arrive.
3. Goods we will not take: anything explosive or flammable, firearms, cash, jewellery, deeds,
perishable food, animals, and anything likely to attract vermin. If you pack such goods without
telling us, we are not responsible for the result and may dispose of them.
4. Access. If a road, lane or entrance cannot safely take our vehicle, we will agree another
way with you before carrying on. Reserve any parking space we need.
5. Delays. We are not liable for delays caused by traffic, weather, road closures, strikes or
other events outside our control. We will keep you informed and finish as soon as we can.
6. Damage. Tell us about visible damage on the day, and other damage in writing soon after.
We may choose to repair or replace an item. We do not cover wear and tear, the inside of
electrical goods, or furniture that was built from a flat pack and moved assembled.
7. Our right to hold goods. We may keep goods until all charges are paid. Storage charges may
apply while we hold them, and these conditions continue to apply during that time.
8. Disputes. Raise any complaint with our office first. If we cannot agree, either side may
take it to the trade body's independent scheme. This does not affect your legal rights.
9. Your data. We keep your name, addresses and phone number to carry out the move and for our
accounts. We do not sell them. Ask us at any time for a copy of what we hold."""

CASES = [
    {"move": "A flat on the second floor (two flights) to a ground floor flat, 18 miles away, "
             "on a Saturday. We want the movers to pack. No piano.",
     "cheapest": "CityLift"},
    {"move": "A house to a house, both entered at ground level (no flights), 32 miles away, on "
             "a Tuesday. There is a piano. We pack ourselves.",
     "cheapest": "CityLift"},
    {"move": "A flat on the third floor (three flights) to a flat on the first floor (one "
             "flight), 6 miles away, on a Wednesday. We want packing. There is a piano.",
     "cheapest": "CityLift"},
]
