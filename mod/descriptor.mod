# License: MPL-2.0 (see LICENSE at repo root).
# 不含原版文件副本（missions/*、common/religions/00_religion.txt 版权属 Paradox）。
name="大明·理学｜Ming Lixue（测试版）"
version="0.1.8"
tags={
	"Religion"
	"Gameplay"
}
picture="thumbnail.png"
supported_version="1.37.*"

# EU4 不按启动器顺序覆盖，按 mod 名字排序、先名者优先；汉化包排在前面会压掉本 mod 的
# gfx/fonts/zh-hans-map.*（就地补了「鄜」「澂」）。声明依赖后本 mod 在其后加载、可覆盖
# （wiki Mod structure §Submod）。.mod 与 descriptor.mod 都必须无 BOM。
# [用户 2026-12-20] 补充汉化包同带 history/countries/MNG - Ming.txt、missions/DOM_Chinese_Missions.txt、
# events/flavorMNG.txt 等，不声明依赖时它会压掉本 mod 的同名文件（任务树混入原版任务、开局 +25 复活）。
dependencies={
	"Chinese Language Mod for 1.37"
	"Chinese Language Supplementary Mod for 1.37"
}
