#!/usr/bin/env bash
# 生成 mod/map 下的地图文件（provinces.bmp 等），这些文件体积大、可重算，
# 不进 git。改了 data/ming_units.json 之后重跑本脚本。
#
# 只跑一步：按 CHGIS 1820 府界重建汉地省界（tools/rebuild_han.py）。
# 2026-11-10 起取代原来的「逐块切分」（tools/gen_province_map.py，保留但不再调用）。
#
# data/dev_targets.json 是「原版 103 个汉地省各自该有多少 dev」的中间产物，
# 由 tools/gen_dev_rebalance.py 一次性算出并入库；正常构建不重跑它，
# 否则会把 4 个非汉地省（承德/德宏/西双版纳/玉门）的历史文件也一起改写。
set -euo pipefail

cd "$(dirname "$0")/.."

pick_python() {
	for c in \
		"$HOME/AppData/Local/Python/bin/python.exe" \
		python3 python; do
		if command -v "$c" >/dev/null 2>&1; then
			if "$c" -c "import numpy, scipy, PIL, shapefile, pyproj" >/dev/null 2>&1; then
				printf '%s' "$c"
				return 0
			fi
		fi
	done
	return 1
}

PY="$(pick_python)" || {
	echo "找不到带 numpy/scipy/Pillow/pyshp/pyproj 的 Python。"
	echo "装：python -m pip install numpy scipy pillow pyshp pyproj"
	exit 1
}

echo "使用 Python：$PY"
"$PY" tools/rebuild_han.py
echo "完成。进游戏前确认 mod/map/provinces.bmp 存在。"
