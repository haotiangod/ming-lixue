#!/usr/bin/env bash
# 把 mod 挂到游戏里（不改游戏目录，只往用户 mod 目录放一个 .mod 描述文件）
# 用法：bash tools/install.sh
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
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

# 用仓库里的模板，把 path 改成当前仓库的 Windows 绝对路径（仓库搬家后重跑一次即可）
sed "s|^path=.*|path=\"${REPO_WIN}/mod\"|" "$REPO/ming_lixue.mod" > "$DESC"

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
