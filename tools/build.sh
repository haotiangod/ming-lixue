#!/usr/bin/env bash
# 生成 mod/map 下的地图文件（provinces.bmp 等），这些文件体积大、可重算，
# 不进 git。改了 data/ming_units.json 或 data/luchuan_units.json 之后重跑本脚本。
#
# 两步，顺序不能换：
#   1. tools/rebuild_han.py     按 CHGIS 1820 府界重建汉地省界（原版 owner=MNG 的 103 省）
#   2. tools/split_luchuan.py   麓川（孟卯 MMA）本土切分 + 西双版纳归明
# 第 1 步会拿原版 provinces.bmp 整张重画，所以第 2 步的产物必须先被它清掉再重做；
# 反过来先跑第 2 步再跑第 1 步，切分会被抹掉。
# 2026-11-10 起取代逐块切分；2026-11-21 切分方案（gen_province_map.py / province_plan.json）已删除。
# 唯一地图构建链就是本脚本三步，禁止调用其它脚本改写 mod/map。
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
echo "—— 汉地重建完成，接着切麓川本土 ——"
"$PY" tools/split_luchuan.py
# 最后一步必须补：rebuild_han.py 会把 mod/common/tradenodes 按原版重算一遍，
# 而真正的源码是 src/state/.../00_tradenodes.txt（新省 5100/5101 在那里）——
# 不跑 build_module，mod 下那份就缺新省，build_module --check 会报不一致。
"$PY" tools/build_module.py --all
echo "完成。进游戏前确认 mod/map/provinces.bmp 存在。"
