# License: MPL-2.0 (see LICENSE at repo root).
# 不含原版文件副本（missions/*、common/religions/00_religion.txt 版权属 Paradox）。
name="Ming Lixue"
version="0.1.5"
tags={
	"Religion"
	"Gameplay"
}
picture="thumbnail.png"
supported_version="1.37.*"
# EU4 不按启动器顺序覆盖，按 mod 名字排序、先名者优先；汉化包排在前面会压掉本 mod 的
# gfx/fonts/zh-hans-map.*（就地补了「鄜」「澂」）。声明依赖后本 mod 在其后加载、可覆盖
# （wiki Mod structure §Submod）。.mod 与 descriptor.mod 都必须无 BOM。
dependencies={
	"Chinese Language Mod for 1.37"
}
