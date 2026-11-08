#!/usr/bin/env bash
# 把 mod 挂到游戏里（不改游戏目录，只往用户 mod 目录放一个 .mod 描述文件）
# 用法：bash tools/install.sh
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"

# 地图文件不进 git，安装前先确保它们存在（没有就现算）。
if [ ! -f "$REPO/mod/map/provinces.bmp" ]; then
	echo "mod/map 缺失，先跑 tools/build.sh 生成……"
	bash "$REPO/tools/build.sh"
fi
MOD_DIR="$HOME/Documents/Paradox Interactive/Europa Universalis IV/mod"
DESC="$MOD_DIR/ming_lixue.mod"

# Git Bash 的 pwd 给的是 /c/Users/... 这种 MSYS 路径，而启动器是 Windows 程序，
# 只认 C:/Users/... 。必须转一次，否则 mod 会静默不出现。
to_win() {
	if command -v cygpath >/dev/null 2>&1; then
		cygpath -m "$1"
	else
		printf '%s' "$1"
	fi
}
REPO_WIN="$(to_win "$REPO")"

mkdir -p "$MOD_DIR"

# .mod 的内容 = mod/descriptor.mod + path 一行。
# 直接从 descriptor.mod 生成，避免版本号在两处不同步（踩过一次）。
# path 用当前仓库的 Windows 绝对路径，仓库搬家后重跑一次即可。
{
	cat "$REPO/mod/descriptor.mod"
	printf 'path="%s/mod"\n' "$REPO_WIN"
} > "$DESC"

echo "已写入：$DESC"
cat "$DESC"
echo
echo "目标目录：$REPO_WIN/mod"
if [ ! -d "$REPO_WIN/mod" ]; then
	echo "警告：上面的目录不存在，检查仓库是否被移动过。"
fi
echo
echo "下一步：打开 EU4 启动器 → 播放集 → 添加 mod → 勾选 Ming Lixue。"
echo "卸载：删掉上面这个文件即可，游戏目录不受影响。"
