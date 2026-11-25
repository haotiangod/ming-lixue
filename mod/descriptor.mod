# License: MPL-2.0 (see LICENSE at repo root).
# 不含原版文件副本（missions/*、common/religions/00_religion.txt 版权属 Paradox）。
name="Ming Lixue"
version="0.1.3"
tags={
	"Religion"
	"Gameplay"
}
picture="thumbnail.png"
supported_version="1.37.*"
# EU4 不按启动器顺序、按名字排序覆盖（先名字者优先），汉化包排在前面会压掉本 mod 的
# gfx/fonts/zh-hans-map.* 补字字体。声明依赖后本 mod 覆盖汉化包（wiki Mod structure §Submod）。
dependencies={
	"Chinese Language Mod for 1.37"
}
