"""The one list of patterns. The README, the commands and the checks all read it."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Pattern:
    number: str
    slug: str
    track: str
    title: str
    job: str

    @property
    def module(self) -> str:
        return f"p{self.number}_{self.slug.replace('-', '_')}"


_ROWS = {
    "Foundations": [
        ("01", "prompt-chaining", "Chain prompts", "Turn a client brief into a quote draft."),
        ("02", "routing", "Route requests", "Send each gym member message to the right desk."),
        ("03", "parallelization", "Run calls in parallel", "Write the copy for a new menu item."),
        ("04", "reflection", "Review your own draft", "Write a job ad that follows house rules."),
        ("05", "tool-calling", "Call tools", "Answer parcel questions from a courier system."),
        ("06", "planning", "Plan before you act", "Plan the opening week of a bakery."),
        ("22", "pydantic-validation", "Validate model output", "Read booking emails into records."),
        ("24", "workflow-orchestration", "Orchestrate a workflow", "Onboard a new tenant."),
        ("26", "state-machines", "Control flow with states", "Move a car repair to pickup."),
    ],
    "Reasoning": [
        ("11", "goal-setting", "Set checkable goals", "Draft a study plan around nurse shifts."),
        ("17a", "chain-of-thought", "Reason step by step", "Price a theme park group visit."),
        ("17b", "self-correction", "Correct mistakes from errors", "Clean a supplier price list."),
        ("17c", "problem-decomposition", "Break down a problem", "Cost a wedding catering order."),
        ("21", "exploration-discovery", "Explore before you answer", "Find why cafe profit fell."),
        ("27", "recursive-agents", "Recurse into sub-tasks", "Total the parts for a garden shed."),
        ("32", "plan-executor", "Split planning from doing", "Prepare a conference room."),
        ("34", "react", "Reason with observations", "Trace a missing pharmacy delivery."),
        ("35", "pev", "Verify every step", "Move a gym plan to a new branch."),
        ("38", "tree-of-thoughts", "Search many reasoning paths", "Seat wedding guests apart."),
        ("39", "mental-loop", "Simulate before acting", "Reorder stock for a florist."),
        ("42", "ensemble", "Vote across answers", "Grade damage on a rental return."),
    ],
    "Memory and knowledge": [
        ("08", "memory-management", "Manage conversation memory", "Track a diner's allergies."),
        ("09", "learning-adaptation", "Learn from corrections", "File expenses the house way."),
        ("14", "knowledge-retrieval", "Answer from documents", "Answer from a holiday policy."),
        ("23", "agentic-rag", "Search until the answer is found", "Answer warranty questions."),
        ("29", "query-rewriter", "Rewrite vague questions", "Search a library from a chat."),
        ("30", "relevancy-check", "Check retrieved text", "Answer parents from school notices."),
        ("31", "data-processing", "Compute answers with code", "Report market stall sales."),
        ("37", "episodic-semantic-memory", "Separate events from facts", "Remember a pet owner."),
        ("41", "graph-memory", "Link facts in a graph", "Find who approves charity spend."),
    ],
    "Tools and MCP": [
        ("10", "mcp", "Connect tools over MCP", "Check seats at a community theatre."),
        ("28", "code-execution", "Run model code safely", "Split a shared house's bills."),
        ("47", "agent-skills", "Load skills on demand", "Write letters for a dental clinic."),
        ("48", "skills-with-mcp", "Attach tools to skills", "Handle desk tasks at a sports club."),
        ("49", "mcp-server", "Build an MCP server", "Share a bike shop's service records."),
        ("50", "tool-search", "Search a large tool set", "Serve a city help line."),
        ("51", "code-mode", "Write code that calls tools", "Chase invoices for a print shop."),
        ("63", "computer-use", "Use a computer by its screen",
         "Move bookings at a barber shop."),
        ("64", "generative-ui", "Generate screens from typed blocks",
         "Show free campsite pitches."),
    ],
    "Many agents": [
        ("07", "multi-agent", "Split work across agents", "Produce a walking tour leaflet."),
        ("15", "inter-agent-communication", "Pass typed messages", "Hand over a flower order."),
        ("25", "subgraphs", "Nest one workflow inside another", "Check a credit union loan."),
        ("36", "blackboard", "Share a blackboard", "Diagnose a faulty greenhouse."),
        ("40", "meta-controller", "Choose the next agent", "Prepare an estate agent listing."),
        ("45", "cellular-automata", "Coordinate through neighbours", "Route warehouse pickers."),
        ("62", "a2a-protocol", "Talk across agents with A2A", "Get a freight partner price."),
    ],
    "Safety and quality": [
        ("13", "human-in-loop", "Ask a person first", "Refund guests at a holiday park."),
        ("18", "guardrails", "Guard input and output", "Answer savings club members."),
        ("19a", "evaluation", "Evaluate with a gold set", "Tag laundrette reviews."),
        ("33", "anonymization", "Hide personal data", "Summarise tenant complaints."),
        ("43", "dry-run", "Preview before you change", "Clean a club mailing list."),
        ("44", "rlhf", "Improve from scored feedback", "Write optician reminders."),
        ("46", "reflexive-metacognitive", "Know what you do not know", "Advise at a garden shop."),
        ("59", "permission-gateway", "Gate every tool call", "Run a school's accounts."),
        ("60", "untrusted-input", "Isolate untrusted text", "Read supplier emails."),
    ],
    "Context engineering": [
        ("52", "context-compaction", "Compact a long history", "Support a broadband fault call."),
        ("53", "subagent-isolation", "Isolate work in subagents", "Compare quotes from movers."),
        ("54", "file-memory", "Keep memory in files", "Track a home renovation."),
        ("55", "long-running-harness", "Resume long runs", "Catalogue donated museum photos."),
    ],
    "Always-on": [
        ("56", "event-inbox", "Queue events in an inbox", "Handle storage door alerts."),
        ("57", "self-timers", "Set your own timers", "Follow up on unpaid class fees."),
        ("58", "outbox", "Send through an outbox", "Warn farmers about weather."),
        ("61", "always-on-teammate", "Run an always-on teammate", "Keep a nursery day on track."),
    ],
    "Production": [
        ("12", "exception-handling", "Recover from failures", "Book taxis on a flaky system."),
        ("16", "resource-optimization", "Cut model cost", "Triage insurance broker post."),
        ("19b", "monitoring", "Trace every call", "Watch a phone shop's chat helper."),
        ("20", "prioritization", "Rank work by rules", "Order a plumber's jobs."),
    ],
}

TRACKS: tuple[str, ...] = tuple(_ROWS)

PATTERNS: tuple[Pattern, ...] = tuple(
    Pattern(number, slug, track, title, job)
    for track, rows in _ROWS.items()
    for number, slug, title, job in rows
)


def find(slug: str) -> Pattern | None:
    return next((p for p in PATTERNS if p.slug == slug), None)
