# CX Agent Type Router Lab

By Aventure Cloud

## Recruiter summary

Routes a contact-center task to a reactive, deliberative, learning, or multi-agent design from latency, planning, feedback, and collaboration signals, with reasons, a fallback, and rejection of a requested type the signals do not support. Offline, deterministic, standard library only, fictional NorthHarvest Care data. 20 tests.

## Architecture

```mermaid
flowchart LR
  Signals[Latency planning feedback collaboration] --> Router{Signal router}
  Router --> Reactive[Reactive]
  Router --> Deliberative[Deliberative]
  Router --> Learning[Learning]
  Router --> Multi[Multi-agent]
```

## How it works

Core logic lives in `src/cx_agent_type_router/core.py` as small dataclasses and pure functions. `demo.py` prints a worked example; `eval_gate.py` checks real behaviour including bypass, reject, and absent-input cases and exits non-zero on failure. Knowledge notes are in `knowledge/`.

## Real run output

`python3 demo.py`:

```text
NorthHarvest Care (fictional) task routing
- Opening-hours answer: reactive (confidence=0.9, fallback=deliberative, override_rejected=False)
    tight latency budget and at most one planning step
- Reschedule with eligibility check: deliberative (confidence=0.85, fallback=reactive, override_rejected=False)
    multi-step, ambiguous, or tool-heavy task needs planning before acting
- Complaint tone coaching from outcomes: learning (confidence=0.85, fallback=deliberative, override_rejected=False)
    repeated cases with usable feedback and time to learn from it
- Refund with damage review: multi_agent (confidence=0.9, fallback=deliberative, override_rejected=False)
    3 specialist roles and 6 planning steps need collaboration
- Password reset link: reactive (confidence=0.9, fallback=deliberative, override_rejected=True)
    tight latency budget and at most one planning step
    requested 'multi_agent' rejected: signals support 'reactive'
Types: reactive = Fast stimulus-response handling for simple, well-known requests., deliberative = Plans several steps, checks options, then acts., learning = Improves from feedback over repeated similar cases., multi_agent = Several specialised agents collaborate and hand off work.
```

`python3 eval_gate.py`:

```text
PASS: sample tasks cover all four agent types
PASS: every decision has reasons and a fallback
PASS: requested type cannot bypass signals
PASS: unknown requested type rejected
PASS: absent planning signal rejected
PASS: negative latency rejected
GATE: PASS
```

## How to run

```bash
python3 demo.py
python3 eval_gate.py
python3 -m pytest -q   # with PYTHONPATH=src, or uv run --with pytest python -m pytest -q
```

## Honest limits

Routing is a rule-based teaching model, not a learned classifier. Real thresholds come from measured latency, failure cost, and handoff quality. Nothing is deployed.
