import re, sys, os, collections
from mission_stats import analyze, strip_comments, tokens, parse, flatten_keys, BASE

FILES = ['DOM_Ottoman_Missions.txt','DOM_Russia_Missions.txt','DOM_Austrian_Missions.txt' if os.path.exists(os.path.join(BASE,'DOM_Austrian_Missions.txt')) else '99_EMP_Austrian_Missions.txt',
         'DOM_Spain_Missions.txt','KoK_Byzantine_Missions.txt','DOM_Britain_Missions.txt','Chinese_Missions.txt']

REWARD_CATS = {
 '永久宣称/核心': ['add_permanent_claim','add_claim','add_core','add_permanent_province_modifier'],
 '征服/割让土地': ['cede_province','change_owner','conquer_province','add_province'],
 '点数': ['add_adm_power','add_dip_power','add_mil_power','add_legitimacy','add_republican_tradition','add_devotion','add_horde_unity','add_meritocracy','add_imperial_authority'],
 '钱/人力/水手': ['add_treasury','add_manpower','add_sailors','add_years_of_income','add_monthly_income'],
 '外交': ['add_opinion','add_trust','add_prestige','add_diplomatic_reputation','add_subject','vassalize','add_royal_marriage'],
 '稳定/正统/威望': ['add_stability','add_prestige','add_legitimacy'],
 '军事加成': ['add_army_tradition','add_navy_tradition','add_country_modifier','add_army_professionalism','add_heavyship','add_transport','create_general','create_admiral','add_unit_type'],
 '政府改革/政策': ['add_government_reform','activate_reform','add_government_power','swap_government','change_government','add_reform_progress','enact_reform'],
 '宗教': ['add_harmony','change_religion','add_church_power','add_authority','consecrate_metropolitan','add_fervor'],
 '殖民/贸易': ['add_colonist','add_merchant','add_diplomat','add_missionary','add_trade_share','create_trade_post'],
 '发展度': ['add_base_tax','add_base_production','add_base_manpower','add_development','change_development'],
 '特殊': ['add_province_modifier','add_country_modifier','add_estate_loyalty','add_estate_influence','add_faction','add_absolutism','add_revolutionary_zeal'],
}

def mission_blocks(fn):
    raw = open(fn, encoding='utf-8', errors='replace').read()
    tree, _ = parse(tokens(strip_comments(raw)), 0)
    out=[]
    for k,v in tree:
        if not isinstance(v,list): continue
        for a,b in v:
            if not isinstance(b,list): continue
            bd = dict((x,y) for x,y in b if not isinstance(y,list))
            if 'position' in bd or 'icon' in bd:
                eff = []
                for x,y in b:
                    if x in ('effect','on_completed') and isinstance(y,list):
                        eff.append(y)
                out.append((a, bd, eff))
    return out

for fn in FILES:
    p = os.path.join(BASE, fn)
    if not os.path.exists(p):
        print('MISSING', fn); continue
    ms = mission_blocks(p)
    bag = collections.Counter()
    for _,_,effs in ms:
        for e in effs: flatten_keys(e, bag)
    print(f"\n=== {fn} missions={len(ms)}")
    for cat, keys in REWARD_CATS.items():
        n = sum(bag[k] for k in keys)
        if n: print(f"  {cat}: {n}")
    print("  top raw:", bag.most_common(18))
