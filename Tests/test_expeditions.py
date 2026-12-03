"""Exercise the release controllers using the conditions and transactions Unity serialized."""
import json
import re
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[1] / "Assets/PocketMiner"
JOBS = json.loads((ASSETS / "Editor/expeditions.json").read_text("utf-8"))["legs"]
COUNTERS = ("ExpDrill", "ExpWorks", "ExpRelay")


def graph(path):
    parts = re.split(r"(?m)^--- !u!(\d+) &(-?\d+)\s*$", path.read_text("utf-8"))
    nodes = dict(zip(parts[2::3], parts[3::3]))
    states = {}
    for kind, uid, body in zip(parts[1::3], parts[2::3], parts[3::3]):
        if kind == "1102":
            name = re.search(r"(?m)^  m_Name: (.+)$", body).group(1)
            states[name] = uid
    return nodes, states


def routes(nodes, states, route):
    request = nodes[states[f"ExpeditionRequest_{route}"]]
    links = request.split("m_Transitions:", 1)[1].split("m_StateMachineBehaviours:", 1)[0]
    ends = {states[f"Expedition_{leg}_{route}_{tier}"]: (leg, tier)
            for leg in range(4) for tier in range(3)}
    result = []
    for uid in re.findall(r"fileID: (-?\d+)", links):
        transition = nodes[uid]
        dest = re.search(r"m_DstState: \{fileID: (-?\d+)\}", transition).group(1)
        if dest not in ends:
            continue
        gates = re.findall(r"m_ConditionMode: (\d+)\s+m_ConditionEvent: (\w+)\s+m_EventTreshold: (-?\d+)", transition)
        behavior = re.search(r"m_StateMachineBehaviours:\s+- \{fileID: (-?\d+)\}", nodes[dest]).group(1)
        effects = re.findall(r"- type: (\d+)\s+name: (\w+)\s+source:\s+value: (-?\d+)", nodes[behavior])
        result.append((ends[dest], gates, effects))
    assert len(result) == 12
    return result


def eligible(branches, values):
    compare = {"3": int.__gt__, "4": int.__lt__, "6": int.__eq__}
    return [(end, effects) for end, gates, effects in branches
            if all(compare[mode](values[name], int(limit)) for mode, name, limit in gates)]


def test_expeditions():
    for name in ("PM_FX.controller", "PM_FX_Quest.controller"):
        nodes, states = graph(ASSETS / "Generated" / name)
        all_routes = [routes(nodes, states, route) for route in range(3)]
        for laps in (0, 2, 3, 11, 12, 98, 99):
            tier = int(laps >= 3) + int(laps >= 12)
            for leg, site in enumerate(JOBS):
                for route, job in enumerate(site["jobs"]):
                    cost = job["cost"] + tier * 10
                    level = job["level"] + tier * 2
                    values = dict(ExpLeg=leg, ExpLaps=laps, SurveyDone=42, Samples=cost)
                    values[job["gear"]] = level
                    for key in ("SurveyDone", "Samples", job["gear"]):
                        assert not eligible(all_routes[route], {**values, key: values[key]-1})
                    [(end, effects)] = eligible(all_routes[route], values)
                    assert end == (leg, tier)
                    expected = [(1, "Samples", -cost), (1, "Shards", 1+tier+route),
                                (1, COUNTERS[route], 1), (0, "Fx_Theme", 11+route),
                                (0, "ExpLeg", (leg+1) % 4)]
                    if leg == 3:
                        expected.append((1, "ExpLaps", 1))
                    expected.append((0, "PM_CoinPulse", 1))
                    assert [(int(op), key, int(v)) for op, key, v in effects] == expected


if __name__ == "__main__":
    test_expeditions()
    print("Expedition gates and rewards passed for both release controllers.")
