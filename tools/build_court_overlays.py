"""Build the two targeted Ming overlays from an installed EU4 1.37 game."""

import re
from pathlib import Path

from mirror_ref import DEFAULT_GAME


EVENT_OVERLAYS = {"events/flavorMNG.txt": {"flavor_mng.57"}}
OVERLAYS = {*EVENT_OVERLAYS, "common/estates/09_eunuchs.txt"}

# D-0070：完成治河任务后停掉原版黄河 / 长江泛滥事件链。
# 原版 flavor_mng.46（黄河，trigger 里 owns = 4196）与 flavor_mng.48（长江，owns = 2145）
# 是 ai = no 的 MTTH 主事件，触发时分别向邻国发 flavor_mng.47 / flavor_mng.49；
# 在两者 trigger 的 owns 行后各加一条 mission_completed 取反，主事件不再成立，整条链随之阻断。
# 用 mission_completed 判定，已完成任务的旧存档同样生效，不新增 flag。
FLOOD_GATES = (
    (rb"^\t\towns = 4196[ \t]*\n", b"forge_task_19xavyp"),  # 南北治河
    (rb"^\t\towns = 2145[ \t]*\n", b"forge_task_8hz7ev"),   # 治理长江
)


def replace_once(data, pattern, replacement, label):
    data, count = re.subn(pattern, replacement, data, flags=re.M)
    if count != 1:
        raise ValueError(f"Expected exactly one EU4 override target: {label} ({count} found)")
    return data


def gate_flood_events(data):
    for anchor, mission in FLOOD_GATES:
        data = replace_once(
            data, anchor,
            lambda match, mission=mission: match[0] + b"\t\tNOT = { mission_completed = " + mission + b" }\n",
            f"flood gating {mission.decode()}",
        )
    return data


def build_overlay(relative_path, fragment):
    game_file = Path(DEFAULT_GAME) / relative_path
    if not game_file.is_file():
        raise ValueError(f"Set EU4_DIR to the installed game to build {relative_path}")
    vanilla = game_file.read_bytes().replace(b"\r\n", b"\n")
    if relative_path in EVENT_OVERLAYS:
        data = replace_once(
            vanilla,
            rb"^country_event = \{[^\n]*\n\tid = flavor_mng\.57[ \t]*\n[\s\S]*?^\}",
            lambda _: fragment.rstrip(b"\n"),
            "flavor_mng.57",
        )
        if relative_path == "events/flavorMNG.txt":
            data = gate_flood_events(data)
        return data

    vanilla = replace_once(
        vanilla, rb"^\t#Capable Ruler\n[\s\S]*?(?=^\tloyalty_modifier = \{\n\t\tdesc = EST_VAL_ADM_FOCUS)",
        b"", "capable-ruler loyalty",
    )
    vanilla = replace_once(
        vanilla, rb"^\t#Loyalty Modifiers", lambda match: fragment + b"\n" + match[0],
        "capable-ruler influence",
    )
    return replace_once(
        vanilla, rb"^\tprivileges = \{\n",
        b"\tprivileges = {\n\t\testate_eunuchs_lixue_pihong\n", "Eunuch privileges",
    )
