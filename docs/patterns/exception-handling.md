# Recover from failures

## The problem

A care home books taxis for its residents. The booking system is flaky. Sometimes it is busy.
Sometimes it books the car and then the reply is lost. Some requests it can never take.

The first try asks up to three times, whatever went wrong. A lost reply leads to a second car.
A wheelchair request fails three times at a firm with no such car.

## How it works

<!-- canvas -->
![Recover taxi bookings from failures.](../images/canvas/exception-handling.svg)

Step through [Recover taxi bookings from failures](https://canvas.learnwithparam.com/case.html#patterns-production/1) one part at a time.
<!-- /canvas -->

The model only reads each request. Code handles each kind of failure its own way.

1. Busy: use a retry. The fault will pass.
2. Lost reply: look first. Book again only if no car is there.
3. This firm cannot: use a fallback and ask the next firm.
4. No firm can: pass the rider to a person.

For example, the reply for Rosa is lost. The code asks the firm if her car exists. It does, so
the code stops there.

### The flow

```mermaid
sequenceDiagram
    participant Code as Your code
    participant City as First firm
    participant Other as Second firm
    participant Person
    Code->>City: book a car
    alt the reply is lost
        Code->>City: is it already booked
        City-->>Code: yes, stop here
    else this firm cannot do it
        Code->>Other: book a car
    else the address is not found
        Code->>Person: please take this one
    end
```

### Concepts

- Asking again after a passing fault is a [retry](../glossary.md#c-retry).
- Asking the second firm is a [fallback](../glossary.md#c-fallback).

## Run it

```bash
uv run lab exception-handling naive
uv run lab exception-handling
```

The run prints each failure and what the code did. Try `--case 2` and `--case 3`.

## Prove it

There are ten rides across three mornings. A ride is right with one correct car. If no car can
come, it is right when a person is told.

| Version | Riders handled right |
| --- | --- |
| Try three times | 4<!-- from: docs/runs/exception-handling.json#naive.value --> |
| Handle each failure | 10<!-- from: docs/runs/exception-handling.json#pattern.value --> |

Now break it. Open the pattern file and find `already_booked`. Make it always return False. Then run the test:

```bash
uv run pytest tests/promises/test_exception_handling.py
```

The test fails, because a lost reply now books two cars.

## Stuck points

- Your own system may not say which kind of failure it was. Then treat it as unknown.
- An unknown failure should go to a person, not into a loop.

## What to watch for

The look before booking needs a system that can answer it. If yours cannot, send a message key
with the booking.

This lab retries at once. A real system should wait a little longer each time.

## Where to go next

Go to [Cut model cost](resource-optimization.md). It spends less on each job.
