"""Build the two targeted Ming overlays from an installed EU4 1.37 game."""

import re
from pathlib import Path

from mirror_ref import DEFAULT_GAME


EVENT_OVERLAYS = {"events/flavorMNG.txt": {"flavor_mng.57"}}
OVERLAYS = {*EVENT_OVERLAYS, "common/estates/09_eunuchs.txt"}


def replace_once(data, pattern, replacement, label):
    data, count = re.subn(pattern, replacement, data, flags=re.M)
    if count != 1:
        raise ValueError(f"Expected exactly one EU4 override target: {label} ({count} found)")
    return data


def build_overlay(relative_path, fragment):
    game_file = Path(DEFAULT_GAME) / relative_path
    if not game_file.is_file():
        raise ValueError(f"Set EU4_DIR to the installed game to build {relative_path}")
    vanilla = game_file.read_bytes().replace(b"\r\n", b"\n")
    if relative_path in EVENT_OVERLAYS:
        return replace_once(
            vanilla,
            rb"^country_event = \{[^\n]*\n\tid = flavor_mng\.57[ \t]*\n[\s\S]*?^\}",
            lambda _: fragment.rstrip(b"\n"),
            "flavor_mng.57",
        )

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
