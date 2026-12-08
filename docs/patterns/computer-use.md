# Use a computer by its screen

## 1. Hook & Goal

**The problem:** A barber shop books customers in an old program. It has no way in for other code. People ring to
move a booking.

The first try is a macro. It repeats the same clicks every day and never looks. A new booking
moves the rows. A notice covers the screen. Then the macro changes the wrong thing, or nothing.

**Your goal:** Run both ways on the same job. Compare this count: changes made correctly. Then break the guard and watch the test fail.

## 2. Picture & Mental Model

<!-- canvas -->
![Use a computer by its screen.](../images/canvas/computer-use.svg)

> **Shows:** how the pattern works in one picture: use a computer by its screen.

<!-- /canvas -->

This is computer use. The model reads a screenshot and asks for one action.

1. Code draws the screen as a picture and sends it with the job.
2. The model asks to click a point or to type, as a [tool](../glossary.md#c-tool) call.
3. A guard refuses any click on a delete button.
4. Code does the action and takes a new picture.

For example, a notice appears. The model clicks OK, then looks again.

```mermaid
sequenceDiagram
    participant Code as Your code
    participant Model
    participant Program
    loop until the job is done
        Code->>Program: take a screenshot
        Code->>Model: the job and the picture
        Model-->>Code: click or type
        alt the button deletes something
            Code->>Code: refuse and say why
        else the action is safe
            Code->>Program: do it
        end
    end
```

> **Shows:** the messages in one run, in order, and what happens when a check fails.

| Word | What it means | On this page |
| --- | --- | --- |
| [computer use](../glossary.md#c-computer-use) | The model works a program by looking at its screen and asking to click and type. | Working a program by sight is computer use. |
| [screenshot](../glossary.md#c-screenshot) | A picture of what is on the screen right now. | The picture of the program is a screenshot. |
| [guard](../glossary.md#c-guard) | A check in code that stops a bad step. | The delete check is a guard. |
| [tool call](../glossary.md#c-tool-call) | A reply where the model asks your code to run a function. | Each action is a tool call. |

## 3. Hands-On Steps

### Step 1: Run the naive version

Start with the way that goes wrong.

```bash
uv run lab computer-use naive
```

Expect: a Measure line that names changes made correctly. A line with the calls, [tokens](../glossary.md#c-token) and cost follows. The saved total for this version is 1<!-- from: docs/runs/computer-use.json#naive.value -->.

**Fix if stuck:** A "no key found" message means the key file is missing. Copy the example file and paste your key.

### Step 2: Run the pattern

```bash
uv run lab computer-use
```

Expect: the same two closing lines. The saved total for the pattern is 3<!-- from: docs/runs/computer-use.json#pattern.value -->.

Add `--case 2` or `--case 3` to try the other cases.

**Fix if stuck:** The model may click one spot again and again. Check that your screen shows a change. Our first screen had no cursor in the box, and the model got stuck there. Code stops after a set number of actions. Look at the printed actions to see where it stuck.

### Step 3: Read the numbers

There are three calls from customers. A call counts when the asked change is saved and nothing
else changed.

| Version | Changes made correctly | Tokens used |
| --- | --- | --- |
| Recorded macro | 1<!-- from: docs/runs/computer-use.json#naive.value --> | 0<!-- from: docs/runs/computer-use.json#naive.tokens --> |
| Look, then act | 3<!-- from: docs/runs/computer-use.json#pattern.value --> | 19132<!-- from: docs/runs/computer-use.json#pattern.tokens --> |

Expect: the two numbers in the table are the totals saved in `docs/runs/computer-use.json`.

**Fix if stuck:** The table adds up every case, and one `uv run lab` run covers one case. Read the saved totals in `docs/runs/computer-use.json`.

### Step 4: Break the guard

Now break it. Open the pattern file and find `risky`. Make it always say no. Then run the test:

```bash
uv run pytest tests/promises/test_computer_use.py
```

Expect: the test fails, because the model can now delete a booking.

**Fix if stuck:** If the test still passes, check that your edit is inside `risky` in `src/agentic_patterns/patterns/p63_computer_use.py`. When you are done, undo it with `git checkout src/agentic_patterns/patterns/p63_computer_use.py`.

## 4. Code Pointer

The pattern is in `src/agentic_patterns/patterns/p63_computer_use.py`. The promise test is `tests/promises/test_computer_use.py`. The saved numbers are in `docs/runs/computer-use.json`.

## 5. Self-Check

**Question:** What should you watch for when you use this pattern?

**Answer:** The program here is drawn by code and is very plain. A real screen is busier and harder.
The macro costs nothing to run. Use a real way in, such as a tool, when there is one.

This lab uses its own click and type tools. Some model makers offer a built in computer tool.
This lab does not use it. Run a real one in a sealed machine.

**Next:** Go to [Generate screens from typed blocks](generative-ui.md). There the model helps build the screen.
