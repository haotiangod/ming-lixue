"""Build the two targeted Ming overlays from an installed EU4 1.37 game."""

import re
from pathlib import Path

from mirror_ref import DEFAULT_GAME


EVENT_OVERLAYS = {"events/flavorMNG.txt": {"flavor_mng.57"}}
CHURCH_ESTATE = "common/estates/01_church.txt"
CHURCH_PRIVILEGES = "common/estate_privileges/01_church_privileges.txt"
CHURCH_NEW_PRIVILEGES = (
    b"estate_church_lixue_qiangjiadianji",
    b"estate_church_lixue_tiaohemaodun",
)
OVERLAYS = {*EVENT_OVERLAYS, "common/estates/09_eunuchs.txt",
            CHURCH_ESTATE, CHURCH_PRIVILEGES}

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


def build_church_overlay(relative_path, vanilla):
    # D-0081：教士（士人）阶层移除原版「神职大臣」（对儒教提供 yearly_harmony），
    # 并挂上本模两项每月民心情特权。整份文件由原版现算，不手改产物。
    if relative_path == CHURCH_PRIVILEGES:
        vanilla = replace_once(
            vanilla,
            rb"^estate_church_clerical_ministers = \{\n[\s\S]*?^\}\n\n?",
            b"", "remove estate_church_clerical_ministers block",
        )
        # 原版「解释自由」授予时会把神职大臣顶掉；该特权已删，这条分支一并去掉，
        # 否则 has_estate_privilege / remove_estate_privilege 仍引用已不存在的键。
        return replace_once(
            vanilla,
            rb"^\ton_granted = \{\n\t\tif = \{\n\t\t\tlimit = \{ has_estate_privilege = estate_church_clerical_ministers \}\n\t\t\tremove_estate_privilege = estate_church_clerical_ministers\n\t\t\}\n\t\telse_if = \{",
            b"\ton_granted = {\n\t\tif = {",
            "remove clerical ministers reference in freedom_of_interpretation",
        )
    vanilla = replace_once(
        vanilla, rb"^\t\testate_church_clerical_ministers\n", b"",
        "remove clerical ministers from estate privilege list",
    )
    added = b"".join(b"\t\t" + name + b"\n" for name in CHURCH_NEW_PRIVILEGES)
    return replace_once(
        vanilla, rb"^\tprivileges = \{\n",
        lambda match: match[0] + added, "church privileges",
    )


def build_overlay(relative_path, fragment):
    game_file = Path(DEFAULT_GAME) / relative_path
    if not game_file.is_file():
        raise ValueError(f"Set EU4_DIR to the installed game to build {relative_path}")
    vanilla = game_file.read_bytes().replace(b"\r\n", b"\n")
    if relative_path in (CHURCH_ESTATE, CHURCH_PRIVILEGES):
        return build_church_overlay(relative_path, vanilla)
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
