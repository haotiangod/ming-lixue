# 设计清单 vs 产物：未落地的重要府（2026-11-21）

## 结论

`data/ming_units.json`（设计清单，208 units + 5 carves = 213 地点）与当前产物（`mod/`，247 省名）
是**两套不同的落地方案**。设计清单用 56 个 area 名（yizhou / pingyang / guanzhong / chuanbei …），
产物 `province_plan.json` 用另一套（jiaodong / shaanbei / longyou / hexi …），只有 11 个 area 同名。
落地时换了方案，设计清单里的一批府/州/卫/司没有被采纳，也没留下"决定不单列"的记录。

## 核对方法（读产物，非读报告）

1. 产物省名：`tools/eu4_loc.py decode mod/localisation/replace/zzzz_lixue_provinces_l_english.yml` → 247 条中文名。
2. 产物英文 id：`mod/map/definition.csv`；产物 area：`mod/map/area.txt`（898 个 area）。
3. 设计清单：`data/ming_units.json` 的 `units` + `carves`，取 `name` / `en` / `chgis`。
4. 三重核对：中文名精确、中文词根（去府/州/卫/司尾字）、英文名。125 个中英都在、61 个词根或改名匹配、
   **27 个中英都不在** = 真缺。
5. 反向验证：这 27 个英文名在原版与 mod 的 `definition.csv` 均无（是设计稿自造名，非原版省改名）；
   其 `chgis` 1820 地名在 `province_plan.json` 全文 0 命中（落地方案未采纳）。

## 27 个未落地地点

type：府 6、州 14、卫 3、司 4。`chgis` 为设计稿给的 1820 对照地名，可用于日后定位府治。

| # | 名称 | 英文 | 类型 | 布政司 | chgis 对照 | 设计 area | 产物现况 |
|---|---|---|---|---|---|---|---|
| 1 | 曹州 | Caozhou | 州 | 山东 | 曹州府 | yizhou_area | 无（山东现为沂州/兖州/登州/莱州） |
| 2 | 青州府 | Qingzhou | 府 | 山东 | 青州府 | yizhou_area | 无 |
| 3 | 解州 | Xiezhou | 州 | 山西 | 解州 | pingyang_area | 无（山西现为太原/平阳/大同） |
| 4 | 绛州 | Jiangzhou | 州 | 山西 | 绛州 | pingyang_area | 无 |
| 5 | 朔州 | Shuozhou | 州 | 山西 | 朔平府 | datong_area | 无（datong_area 现有阳和卫/偏头关/代州/大同府/宁武关） |
| 6 | 商州 | Shangzhou | 州 | 陕西 | 商州 | guanzhong_area | 无（陕西现为西安/凤翔/延安） |
| 7 | 鄜州 | FuzhouShaanxi | 州 | 陕西 | 鄜州 | shanbei_area | 无 |
| 8 | 绥德州 | Suide | 州 | 陕西 | 绥德州 | shanbei_area | 无 |
| 9 | 巩昌府 | Gongchang | 府 | 陕西 | 巩昌府 | longxi_area | 无（现为秦州/平凉府） |
| 10 | 阶州 | Jiezhou | 州 | 陕西 | 阶州 | longxi_area | 无 |
| 11 | 肃州卫 | SuzhouGansu | 卫 | 陕西 | 肃州 | gansu_area | 无（gansu_area 现有兰州/中卫/靖虏卫，河西另有甘州卫/凉州卫/西宁卫） |
| 12 | 抚州府 | FuzhouJiangxi | 府 | 江西 | 抚州府 | jian_area | 无（江西现为吉安府/建昌府） |
| 13 | 施州卫 | Shizhou | 卫 | 湖广 | 施南府 | shinan_area | 无（现为辰州府/永顺司） |
| 14 | 眉州 | Meizhou | 州 | 四川 | 眉州 | chuanxi_area | 无（四川现为成都府/嘉定州） |
| 15 | 邛州 | Qiongzhou | 州 | 四川 | 邛州 | chuanxi_area | 无 |
| 16 | 顺庆府 | Shunqing | 府 | 四川 | 顺庆府 | chuanbei_area | 无（2170 原为顺庆府，本轮前已改名松潘卫） |
| 17 | 龙安府 | Longan | 府 | 四川 | 龙安府 | chuanbei_area | 无（PROGRESS.md:206 记卡在 4977 蓬州/2170 占用，脚本不支持嵌套切分） |
| 18 | 石砫司 | Shizhu | 司 | 四川 | 石砫厅 | chuandong_area | 无（现为涪州/忠州/夔州府/重庆府） |
| 19 | 酉阳司 | Youyang | 司 | 四川 | 酉阳州 | chuandong_area | 无 |
| 20 | 泸州 | LuzhouSichuan | 州 | 四川 | 泸州 | chuannan_area | 无（现为叙州府/遵义府/真安州/乌蒙府） |
| 21 | 东川府 | Dongchuan | 府 | 四川 | 东川府 | chuannan_area | 无 |
| 22 | 茂州 | Maozhou | 州 | 四川 | 茂州、杂谷厅 | chuanxibei_area | 无 |
| 23 | 小金川司 | Xiaojinchuan | 司 | 四川 | 懋功厅 | chuanxibei_area | 无 |
| 24 | 北胜州 | Beisheng | 州 | 云南 | 永北厅 | dianxi_area | 无（云南现为大理府/蒙化府） |
| 25 | 水西司 | Shuixi | 司 | 贵州 | 大定府 | qianxi_area | 无 |
| 26 | 安南卫 | AnnanWei | 卫 | 贵州 | 兴义府 | qianxi_area | 无 |
| 27 | 罗定州 | Luoding | 州 | 广东 | 罗定州 | zhaoqing_area | 无（现为肇庆府/高州府） |

## 相关但已匹配的改名（不算缺）

澂江府→澄江府、宁武所→宁武关、永宁司→永宁州、平越府→平越卫、越巂卫→越西卫，
以及 60 个仅词根匹配（顺天府/保定府/太原府 等产物同名）——这 65 个已有对应省，不列入缺失。

## 补建前提（未执行，供日后决策）

每个府要落地，需先定三件产物和设计都没有的数据：
1. **府治坐标**（经纬度）——`ming_units.json` 的 units 无 `seat` 字段，只有 carves 有；
2. **从哪个现存省切出**——设计 area 在产物里大多不存在，无法按 area 自动对应；
3. **切分后 id / loc / history / area 同步**——`gen_province_map.py` 全量重建 + 校验 id 连续性。

其中龙安府另有一个已知技术卡点：需先解决 2170（现松潘卫）与 4977（现蓬州）的嵌套切分
（PROGRESS.md:206-215）；松潘卫已落地，龙安府仍缺。

## 状态

本文件只是清单，**未改任何产物**。是否补、补哪几个、按什么坐标与源省切分，属内容决策。
