-- [AI 2026-11-07] 金玺诏书（教廷“颁布诏书”）不收费。
-- 原版 common/defines.lua:2656 PICK_GOLDEN_BULL_COST = 400，付的是教廷国库。
-- 用户 18:41 指令：把花费写为 0。
-- 注意：这是全局常量，天主教廷的选诏书也会变成 0（本 mod 无意为天主教保留收费）。
NDefines.NReligion.PICK_GOLDEN_BULL_COST = 0
