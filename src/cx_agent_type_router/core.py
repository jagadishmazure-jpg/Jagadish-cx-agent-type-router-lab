from dataclasses import dataclass

AGENT_TYPES = {
    "reactive": "Fast stimulus-response handling for simple, well-known requests.",
    "deliberative": "Plans several steps, checks options, then acts.",
    "learning": "Improves from feedback over repeated similar cases.",
    "multi_agent": "Several specialised agents collaborate and hand off work.",
}

@dataclass(frozen=True)
class TaskSignals:
    name: str
    latency_budget_ms: int
    planning_steps: int
    needs_feedback_learning: bool
    collaborators: int
    tool_count: int = 0
    ambiguity: float = 0.0
    requested_type: str | None = None

    def __post_init__(self):
        if not self.name or not self.name.strip():
            raise ValueError("name is required")
        if self.latency_budget_ms is None or self.latency_budget_ms <= 0:
            raise ValueError("latency_budget_ms must be positive")
        if self.planning_steps is None or self.planning_steps < 0:
            raise ValueError("planning_steps must be >= 0")
        if self.collaborators is None or self.collaborators < 0:
            raise ValueError("collaborators must be >= 0")
        if self.tool_count < 0:
            raise ValueError("tool_count must be >= 0")
        if not 0 <= self.ambiguity <= 1:
            raise ValueError("ambiguity must be 0..1")
        if self.requested_type is not None and self.requested_type not in AGENT_TYPES:
            raise ValueError(f"unknown requested_type: {self.requested_type}")

@dataclass(frozen=True)
class RouteDecision:
    task: str
    agent_type: str
    reasons: tuple
    confidence: float
    fallback: str
    override_rejected: bool

def route_task(signals: TaskSignals) -> RouteDecision:
    reasons = []
    if signals.collaborators >= 2 and signals.planning_steps >= 3:
        agent_type, confidence, fallback = "multi_agent", 0.9, "deliberative"
        reasons.append(f"{signals.collaborators} specialist roles and {signals.planning_steps} planning steps need collaboration")
    elif signals.needs_feedback_learning and signals.latency_budget_ms > 1000:
        agent_type, confidence, fallback = "learning", 0.85, "deliberative"
        reasons.append("repeated cases with usable feedback and time to learn from it")
    elif signals.planning_steps >= 4 or signals.ambiguity >= 0.6 or signals.tool_count >= 4:
        agent_type, confidence, fallback = "deliberative", 0.85, "reactive"
        reasons.append("multi-step, ambiguous, or tool-heavy task needs planning before acting")
    elif signals.latency_budget_ms <= 500 and signals.planning_steps <= 1:
        agent_type, confidence, fallback = "reactive", 0.9, "deliberative"
        reasons.append("tight latency budget and at most one planning step")
    elif signals.planning_steps >= 2:
        agent_type, confidence, fallback = "deliberative", 0.7, "reactive"
        reasons.append("a few planning steps, no collaboration or learning signal")
    else:
        agent_type, confidence, fallback = "reactive", 0.7, "deliberative"
        reasons.append("simple task with no planning, learning, or collaboration signal")
    if signals.needs_feedback_learning and agent_type == "reactive":
        reasons.append("learning signal ignored: latency budget leaves no room to learn online")
    override_rejected = bool(signals.requested_type and signals.requested_type != agent_type)
    if override_rejected:
        reasons.append(f"requested '{signals.requested_type}' rejected: signals support '{agent_type}'")
    return RouteDecision(signals.name, agent_type, tuple(reasons), confidence, fallback, override_rejected)

def route_all(tasks):
    if not tasks:
        raise ValueError("at least one task is required")
    return [route_task(t) for t in tasks]

def sample_tasks():
    return [
        TaskSignals("Opening-hours answer", 300, 0, False, 0),
        TaskSignals("Reschedule with eligibility check", 5000, 5, False, 1, tool_count=3, ambiguity=0.4),
        TaskSignals("Complaint tone coaching from outcomes", 60000, 2, True, 1),
        TaskSignals("Refund with damage review", 30000, 6, False, 3, tool_count=4),
        TaskSignals("Password reset link", 400, 1, False, 0, requested_type="multi_agent"),
    ]
