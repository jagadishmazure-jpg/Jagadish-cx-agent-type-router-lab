import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_agent_type_router.core import *

failures = []
def check(name, cond):
    print(f"{'PASS' if cond else 'FAIL'}: {name}")
    if not cond: failures.append(name)

decisions = route_all(sample_tasks())
check("sample tasks cover all four agent types",
      {d.agent_type for d in decisions} == set(AGENT_TYPES))
check("every decision has reasons and a fallback",
      all(d.reasons and d.fallback for d in decisions))
trivial = TaskSignals("Hours", 300, 0, False, 0, requested_type="multi_agent")
d = route_task(trivial)
check("requested type cannot bypass signals", d.agent_type == "reactive" and d.override_rejected)
for label, make in [("unknown requested type rejected", lambda: TaskSignals("X", 100, 0, False, 0, requested_type="swarm")),
                    ("absent planning signal rejected", lambda: TaskSignals("X", 100, None, False, 0)),
                    ("negative latency rejected", lambda: TaskSignals("X", -1, 0, False, 0))]:
    try:
        make(); check(label, False)
    except ValueError:
        check(label, True)
print("GATE: " + ("PASS" if not failures else f"FAIL {failures}"))
sys.exit(0 if not failures else 1)
