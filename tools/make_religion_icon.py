#!/usr/bin/env python3
"""Build the three EU4 religion atlases from vanilla art and the school icons."""

import struct
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
GAME_GFX = Path("C:/Program Files (x86)/Steam/steamapps/common/Europa Universalis IV/gfx/interface")
SOURCE_GFX = ROOT / "src/religion/gfx/school_icons"
OUT_GFX = ROOT / "mod/gfx/interface"

# Religion icon numbers are one-based. Frame 32 is reserved and stays transparent.
FRAMES = {9: "lixue", 30: "xinxue", 31: "jingxue"}
TARGETS = {
    "icon_religion.dds": 64,
    "country_icon_religion.dds": 64,
    "icon_religion_small.dds": 32,
}


def write_dds(path, image, template_header):
    """Keep the vanilla uncompressed BGRA header and update the atlas dimensions."""
    width, height = image.size
    header = bytearray(template_header)
    struct.pack_into("<III", header, 12, height, width, width * 4)
    path.write_bytes(header + image.tobytes("raw", "BGRA"))


def main():
    icons = {}
    for number, name in FRAMES.items():
        with Image.open(SOURCE_GFX / f"{name}.png") as art:
            icons[number] = art.convert("RGBA")

    OUT_GFX.mkdir(parents=True, exist_ok=True)
    for name, size in TARGETS.items():
        source = GAME_GFX / name
        header = source.read_bytes()[:128]
        with Image.open(source) as vanilla:
            if vanilla.size != (29 * size, size):
                raise ValueError(f"{source}: unexpected vanilla atlas size {vanilla.size}")
            atlas = Image.new("RGBA", (32 * size, size))
            atlas.paste(vanilla.convert("RGBA"), (0, 0))
        for number, icon in icons.items():
            frame = icon.resize((size, size), Image.Resampling.LANCZOS)
            atlas.paste(frame, ((number - 1) * size, 0))
        write_dds(OUT_GFX / name, atlas, header)
        print(f"{name}: {atlas.width}x{atlas.height}")


if __name__ == "__main__":
    main()
