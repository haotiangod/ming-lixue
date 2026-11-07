-- [AI 2026-11-07] 用户 20:54 / 20:58 纠正原版机制：
--   虔诚 -100..100。<= -75 时可点低端按钮：得人力，并把虔诚 +50（PIETY_COST = 0.50）。
--   >= +75 时可点高端按钮：花 50 虔诚，得 -2 腐败。
--   两个数值就是 NReligion.PIETY_MANPOWER / PIETY_CORRUPTION（原版 defines.lua:2555-2556）。
--
-- 事实：行动类型（人力 / 腐败）写在引擎里，脚本没有 hook 能把它换成"融合宗教 / 转宗教"。
-- 能改的只有这两个数值，所以这里清零，让按钮不再发原版奖励；
-- 玩家要的两种效果改由事件承载（events/zz_lixue_yearly.txt 的 lixue.3 / lixue.4），
-- 事件的消耗仍是原版那 50 点虔诚。
--
-- 之前我把 -2 稳定度写成虔诚按钮的效果，是错的：那是别的改革决议的 tooltip。
--
-- [AI 数值] 占位，待调。

NDefines.NReligion.PIETY_CORRUPTION = 0
NDefines.NReligion.PIETY_MANPOWER = 0
