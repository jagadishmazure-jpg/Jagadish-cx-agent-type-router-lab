import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent / "src"))
from cx_agent_type_router.core import AGENT_TYPES, route_all, sample_tasks

print("NorthHarvest Care (fictional) task routing")
for d in route_all(sample_tasks()):
    print(f"- {d.task}: {d.agent_type} (confidence={d.confidence}, fallback={d.fallback}, "
          f"override_rejected={d.override_rejected})")
    for r in d.reasons:
        print(f"    {r}")
print("Types:", ", ".join(f"{k} = {v}" for k, v in AGENT_TYPES.items()))
