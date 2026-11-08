#!/usr/bin/env bash
# 生成 mod/map 下的地图文件（provinces.bmp 等），这些文件体积大、可重算，
# 不进 git。改了 data/province_plan.json 或 data/dev_targets.json 之后重跑本脚本。
#
# 顺序不能反：
#   1 gen_dev_rebalance.py  按汉地目标重分配 dev，产出 data/dev_targets.json
#   2 gen_province_map.py   按 plan 切省；读 dev_targets.json 决定切出来的 dev
set -euo pipefail

cd "$(dirname "$0")/.."

pick_python() {
	for c in \
		"$HOME/AppData/Local/Python/bin/python.exe" \
		python3 python; do
		if command -v "$c" >/dev/null 2>&1; then
			if "$c" -c "import numpy, scipy, PIL" >/dev/null 2>&1; then
				printf '%s' "$c"
				return 0
			fi
		fi
	done
	return 1
}

PY="$(pick_python)" || {
	echo "找不到带 numpy/scipy/Pillow 的 Python。"
	echo "装：python -m pip install numpy scipy pillow"
	exit 1
}

echo "使用 Python：$PY"
"$PY" tools/gen_dev_rebalance.py
"$PY" tools/gen_province_map.py
echo "完成。进游戏前确认 mod/map/provinces.bmp 存在。"
