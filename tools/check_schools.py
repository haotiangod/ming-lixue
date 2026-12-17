"""Local 0.1.8 regression tests. Interprets the subset exercised by the tests;
does not start EU4, resolve engine scope globally or model real propagation.
Run after tools/build_module.py --all and tools/build_loc.py.
"""
from pathlib import Path
from itertools import product
from collections import Counter, defaultdict
from copy import deepcopy
import re
import struct
import sys
from mission_stats import parse, strip_comments, tokens
from package_release import check_tea, MISSION

root = Path(__file__).resolve().parents[1]
mod = Path(sys.argv[1]).resolve() if len(sys.argv) == 2 else root/'mod'


def raw(p):
    return (mod/p).read_text(encoding='utf-8-sig', errors='replace')


def tree(p):
    src = strip_comments(raw(p))
    terms = tokens(src)
    data, end = parse(terms)
    assert terms.count('{') == terms.count('}') and end == len(terms), p
    return data


def values(body, key):
    return [v for k, v in body if k == key]


def walk(body):
    for k, v in body:
        yield k, v
        if isinstance(v, list):
            yield from walk(v)


def table(files):
    return {k: v for path in files for k, v in tree(path) if isinstance(v, list)}


def yml():
    out = {}
    for file in (root/'_local').glob('*.yml'):
        for key, value in re.findall(r'^\s*([\w.]+):\d*\s*"([^"\n]*)"', file.read_text(encoding='utf-8-sig'), re.M):
            if key.startswith(('lixue_book', 'forge_branch_', 'lixue_temp_')):
                assert key not in out and value and '路线 A' not in value, (file, key)
            out[key] = value
    return out


loc = yml()
series = tree(MISSION)
missions = {k: dict(v) for _, b in series if isinstance(b, list)
            for k, v in b if isinstance(v, list) and 'position' in dict(v)}
assert len(missions) == 106
assert len(series) == 10
assert set(dict(b)['slot'] for _, b in series) == set(map(str, range(1, 11)))
assert len({(dict(b)['slot'], dict(t)['position']) for _, b in series
            for _, t in b if isinstance(t, list) and 'position' in dict(t)}) == 106
assert len({loc[k+'_desc'] for k in missions}) == 106
events = {}
for f in ['zz_lixue_book', 'zz_lixue_yearly', 'zz_lixue_qiancheng', 'zz_lixue_northeast',
          *('forge_branch_%s_choices' % j for j in range(1, 6))]:
    data = tree('events/'+f+'.txt')
    ns = dict(data)['namespace']
    for event in values(data, 'country_event') + values(data, 'province_event'):
        key = dict(event)['id']
        assert key.startswith(ns+'.') and key not in events, key
        events[key] = event
fx = table(['common/scripted_effects/zz_lixue_book_effects.txt',
            'common/scripted_effects/zz_lixue_effects.txt'])
triggers = table(['common/scripted_triggers/zz_lixue_religion_triggers.txt'])
mods = table(['common/event_modifiers/zz_lixue_book_modifiers.txt'])
assert len(mods) == 19
sprites = {dict(s)['name'].strip('"'): dict(s) for f in ['zz_lixue_religion', 'zz_lixue_mission_icons']
           for t, sets in tree('interface/'+f+'.gfx') if t == 'spriteTypes'
           for k, s in sets if k == 'spriteType'}


def asset(key, size, frames=1):
    entry = sprites[key]
    assert int(entry.get('noOfFrames', 1)) == frames
    file = mod / entry['texturefile'].strip('"').replace('//', '/')
    data = file.read_bytes()
    assert data[:4] == b'DDS ' and struct.unpack_from('<II', data, 12) == size[::-1]
    assert len(data) == 128 + size[0]*size[1]*4
    alpha = data[131::4]
    assert max(alpha) == 255 and min(alpha) == (255 if size[0] == 512 else 0)
    if frames == 2:
        step = size[0]*4
        a, b = [b''.join(data[i+j:i+j+step//2] for i in range(128, len(data), step))
                for j in [0, step//2]]
        assert a != b
    return file


centers = dict(tree('common/religious_conversions/zz_lixue_conversions.txt'))
for school in ('lixue', 'xinxue', 'jingxue'):
    pic = 'LIXUE_'+school.upper()+'_eventPicture'
    asset(pic, (512,132))
    assert any(dict(event).get('picture') == pic for event in events.values())
    icon = 'lixue_mission_'+school
    asset(icon, (59,63))
    assert any(v['icon'] == icon for v in missions.values())
    if school != 'lixue':
        c = dict(centers[school+'_center_of_reformation'])
        assert c['religion'] == school and c['map_icon'] == 'GFX_lixue_center_'+school
        asset(c['map_icon'], (76,38), 2)
        assert any(('add_reform_center', school) in list(walk(v)) for v in events.values())
for key, ev in events.items():
    if key.startswith(('lixue_book.', 'forge_branch_')):
        assert dict(ev)['is_triggered_only'] == 'yes'
        assert dict(ev)['picture'] in sprites
        for k,v in walk(ev):
            if k in ['title','desc','custom_tooltip','name'] and isinstance(v,str):
                assert v in loc, (key,k,v)
            if k.startswith('lixue_') and v == 'yes':
                assert k in fx or k in triggers, (key,k)
            if k in ['add_province_modifier', 'add_country_modifier']:
                assert dict(v)['name'] in mods
            if k == 'country_event':
                assert dict(v)['id'] in events
for i in range(1,6):
    event = 'forge_branch_%d.1' % i
    assert sum(1 for m in missions.values() for k,v in walk(m['effect'])
               if k == 'country_event' and dict(v)['id']==event) == 1
for k,v in missions.items():
    for a,b in walk(v['effect']):
        if a == 'custom_tooltip' and b.startswith('lixue_book_'):
            assert b in loc,b
print('Assets + entry points: 3 banners, 3 task icons, 2 two-frame map icons, 5 hearings; 106 nodes/10 columns')


class Model:
    def __init__(self):
        self.f = {'lixue_yishi_cap_inited','lixue_harmonized_mahayana','lixue_jing_chosen'}
        self.cc = {'harmonized_mahayana'}
        self.cl = 'lixue_jing_chunqiu'
        self.religion = 'confucianism'
        self.v = defaultdict(float, lixue_yishi_max=30, lixue_yishi_min=-30, lixue_gewu_count=5)
        self.num = Counter(adm_power=250, stability=2, religious_unity=1)
        self.events = []
        self.seed = []
        self.owned = set()

    def check(self, pairs):
        return all(self.is_true(a,b) for a,b in pairs)

    def is_true(self,k,v):
        if k == 'OR': return any(self.is_true(a,b) for a,b in v)
        if k == 'AND': return self.check(v)
        if k == 'NOT': return not self.check(v)
        if k == 'custom_trigger_tooltip': return self.check([(a,b) for a,b in v if a!='tooltip'])
        if k in triggers: return self.check(triggers[k]) == (v == 'yes')
        if k == 'has_country_flag': return v in self.f
        if k == 'religion': return v == self.religion
        if k == 'has_personal_deity': return v == self.cl
        if k == 'any_owned_province':
            if 'religion' in dict(v): return dict(v)['religion'] in self.owned
            return True  # representative non-capital without a center
        if k == 'check_variable':
            q = dict(v)
            return self.v[q['which']] >= float(q['value'])
        if k in ('adm_power','stability','religious_unity','num_of_rebel_controlled_provinces'):
            return self.num[k] >= float(v)
        if k == 'always': return v == 'yes'
        raise AssertionError(('unexpected trigger', k, v))

    def do(self, body):
        matched = False
        for k,v in body:
            if k in ('trigger','ai_chance','name','limit','custom_tooltip','enable_religion','picture'):
                continue
            if k in ('if', 'else_if', 'else'):
                if k == 'if': matched = False
                if not matched and self.check(dict(v).get('limit',[])):
                    self.do(v)
                    matched = True
            elif k == 'hidden_effect': self.do(v)
            elif k in fx and v == 'yes': self.do(fx[k])
            elif k == 'set_country_flag': self.f.add(v)
            elif k == 'clr_country_flag': self.f.discard(v)
            elif k == 'change_religion':
                self.religion, self.cl = v, ''  # conservative loss of the previous deity
            elif k == 'change_personal_deity': self.cl = v
            elif k in ('change_variable','set_variable'):
                q = dict(v)
                if k == 'change_variable': self.v[q['which']] += float(q['value'])
                else: self.v[q['which']] = float(q['value'])
            elif k == 'add_country_modifier': self.cc.add(dict(v)['name'])
            elif k == 'remove_country_modifier': self.cc.discard(v)
            elif k == 'country_event':
                q = dict(v)
                self.events.append((q['id'], int(q.get('days','0'))))
            elif k == 'random_owned_province':
                if 'add_reform_center' in dict(v): self.seed.append(dict(v)['add_reform_center'])
            elif k in ('add_adm_power','add_mil_power','add_dip_power','add_prestige'):
                self.num[k[4:]] += float(v)
            elif k in ('capital_scope','set_global_flag','add_navy_tradition','add_corruption','change_government_reform_progress'):
                pass  # out of scope, not evaluated
            else: raise AssertionError(('unexpected effect',k,v))

    def enter(self,k):
        ev = events[k]
        assert self.check(dict(ev).get('trigger',[])), (k,self.f)
        self.do(dict(ev).get('immediate',[]))
        return self.available(k)

    def available(self,k):
        return [i for i,a in enumerate(values(events[k],'option')) if self.check(dict(a).get('trigger',[]))]

    def pick(self,k,i):
        assert i in self.available(k),(k,i,self.available(k))
        self.do(values(events[k],'option')[i])



def closed(model, event):
    assert not model.check(dict(events[event])['trigger']), (event, model.f)


def take(model, event, option):
    model.enter(event)
    model.pick(event, option)
    closed(model, event)


def next_choice(model, name, days, option):
    assert (name, days) in model.events, (name, days, model.events)
    model.events.remove((name, days))
    take(model, name, option)


def book(seq):
    return 'lixue_book.' + str(seq)


religions = ('confucianism', 'xinxue', 'jingxue')
paths = ['lixue_path_'+i for i in ['lixue', 'xinxue', 'jingxue', 'yiduan']]
studies = ('bupian', 'chunqiu', 'yi', 'shu', 'shi', 'li')
record = 0
for origin, study, up, first, patron in product(religions, studies, (False, True), range(3), range(3)):
    w = Model()
    w.religion = origin
    w.cl = 'lixue_jing_' + study + ('_up' if up else '')
    if up:
        w.f.add('lixue_up_' + study + '_1')
    w.f.add(paths[religions.index(origin)])
    take(w, 'lixue.10', 0)
    take(w, 'forge_branch_5.1', first)
    assert {k for k in w.f if k.startswith('forge_branch_5_route_')} == {'forge_branch_5_route_'+str(first+1)}
    take(w, 'lixue.20', int(patron == 2))
    assert w.religion == origin and w.seed == ['xinxue', 'jingxue']
    if patron != 2:
        assert w.num['adm_power'] == 225
        next_choice(w, book(5), 30, patron)
    else:
        assert w.v['lixue_gewu_count'] == 7
    assert not w.events
    for chosen, count in enumerate([2,2,3]):
        for policy, success in product(range(count), (False, True)):
            m = deepcopy(w)
            take(m, book(1), chosen)
            assert m.num['adm_power'] == w.num['adm_power'] + 25*(first == chosen)
            assert m.f.intersection(paths) == {paths[chosen]}
            assert m.religion == religions[chosen] and m.cl == w.cl
            assert not any(f.startswith('lixue_book_keep_') for f in m.f)
            assert ('lixue_jingxue' in m.f) == (chosen == 2)
            assert {'lixue_book_fixed', 'lixue_book_review_pending', 'lixue_harmonized_mahayana'} <= m.f
            assert 'harmonized_mahayana' in m.cc
            assert m.available('lixue.12') == [4, 5]
            next_choice(m, book(2+chosen), 1, policy)
            if chosen == 2 and policy == 1 and patron == 2:
                next_choice(m, book(5), 5, first % 2)
            assert m.events == [(book(11+chosen),1095)]
            if chosen == 0:
                m.v['lixue_gewu_count'] = 10 if success else 9
            elif chosen == 1:
                m.num['stability'] = int(success or first == 1)
                m.num['num_of_rebel_controlled_provinces'] = int(not success and first == 1)
            elif policy == 0:
                m.num['adm_power'] = 50 if success else 49
            elif policy == 1 and not success:
                # Exercise the recovery option for an interrupted collation.
                m.f.difference_update({'lixue_book_notes','lixue_book_abridged'})
            elif policy == 2:
                m.num['religious_unity'] = .9 if success else .899
            dest = book(11+chosen)
            fallback, target = (1,0) if chosen != 2 else (3,policy)
            assert m.available(dest) == ([target,fallback] if success else [fallback])
            before = m.num.copy()
            next_choice(m, dest, 1095, target if success else fallback)
            assert 'lixue_book_review_pending' not in m.f and not m.events
            assert m.cl == w.cl and m.religion == religions[chosen]
            if success and chosen == 2 and policy == 0:
                assert m.num['adm_power'] == 0 and 'lixue_book_use' in m.cc
            if success and chosen == 2 and policy == 1:
                reward = 'adm_power' if 'lixue_book_notes' in m.f else 'dip_power'
                assert m.num[reward] == before[reward]+25
            if success and chosen == 2 and policy == 2:
                assert 'lixue_book_strict' in m.cc
                assert m.v['lixue_yishi'] == w.v['lixue_yishi']+15
            record += 1
print(f'Book & review: {record} paths, including six classics x 2 tiers, 3 starting creeds and recovery')

w = Model()
w.num['adm_power'] = 24
closed(w, 'lixue.20')
w.do(fx['lixue_convene_jingxue'])
w.do(fx['lixue_convene_jingxue'])
assert w.events == [('lixue.20', 1)] and w.available('lixue.20') == [1]
next_choice(w, 'lixue.20', 1, 1)
w.do(fx['lixue_convene_jingxue'])
assert not w.events
assert w.available('lixue.12') == [0, 1]
w.v['lixue_gewu_count'] = 20
assert w.available('lixue.12') == [0, 1, 2, 3]
for i in range(4):
    c = deepcopy(w)
    c.enter('lixue.12')
    c.pick('lixue.12',i)
    assert c.f.intersection(paths) == {paths[[1,2,3,0][i]]}
    take(c,book(1),0)
    assert c.available(book(2)) == [1] and c.f.intersection(paths) == {paths[0]}
    assert not c.cc.intersection(paths)
for i in range(2):
    w.do(fx['lixue_test_shixue'])
assert w.events == [('lixue.21',1)]
w.pick('lixue.21',0)
w.do(fx['lixue_test_shixue'])
assert w.events == [('lixue.21',1)] and 'lixue_gewuxue' in w.f and 'lixue_shixue_pending' not in w.f

for x, study, up in product(range(-100,101), ('bupian','yi'), ('','_up')):
    m = Model()
    m.cl = 'lixue_jing_'+study+up
    m.v['lixue_yishi'] = x
    m.do(fx['lixue_set_fuse_years'])
    m.do(fx['lixue_set_qiancheng_mag'])
    m.do(fx['lixue_update_huayi'])
    m.do(fx['lixue_drift_qiancheng'])
    pos = sum(x >= threshold for threshold in [-60,-20,0,20,60])
    speed = [-3,-2,-1,1,2,3][pos]
    assert m.v['lixue_fuse_left'] == [3,10,20,20,40,200][pos]
    assert m.v['lixue_qiancheng_mag'] == abs(speed)*(1+(study=='bupian'))
    assert m.v['lixue_qiancheng'] == speed
    assert sum(f.startswith('lixue_huayi_') for f in m.cc) == 1
    assert [j for j,d in enumerate(values(events['lixue.41'],'desc')) if m.check(dict(d)['trigger'])] == [pos]
    m.do(fx['lixue_refresh_debate'])
    assert m.v['lixue_yishi'] == min(30,max(-30,x))
fuse = {v for k,v in walk(triggers['lixue_has_fuse_target']) if k=='religion'}
assert len(fuse) == 27
for religion in fuse:
    w = Model()
    w.f.clear()
    assert not w.check(triggers['lixue_has_fuse_target'])
    w.owned = {religion}
    assert w.check(triggers['lixue_has_fuse_target'])
    w.f.add('lixue_harmonized_'+religion)
    assert not w.check(triggers['lixue_has_fuse_target'])
print('Debate: thresholds -100..100 x 4, 27 individual faiths, provisional rulings, duplicate guards OK')



# A small province evaluator for measured mission requirements and highlights.
# ROOT is always the test country. Numeric scopes are explicit province IDs.
by_title = {loc[k+'_title']:v for k,v in missions.items()}


class Provinces:
    def __init__(self):
        self.ps = {}
        self.root = {'capital':'1816'}
        self.raiders = []
        self.count = 0

    def test(self, pairs, p):
        return all(self.eval(k,v,p) for k,v in pairs)

    def eval(self, k, v, p):
        if k == 'AND': return self.test(v,p)
        if k == 'OR': return any(self.eval(a,b,p) for a,b in v)
        if k == 'NOT': return not self.test(v,p)
        if k == 'ROOT': return self.test(v,self.root)
        if k.isdigit(): return self.test(v, self.ps[k])
        if k == 'any_country': return any(self.test(v,r) for r in self.raiders)
        if k == 'has_privateer_share_in_trade_node':
            assert dict(v)['who'] == 'PREV'
            return p.get('privateer',0) >= float(dict(v)['share'])
        if k == 'num_of_owned_provinces_with':
            cond = [(a,b) for a,b in v if a!='value']
            return sum(x.get('owned_by') == 'ROOT' and self.test(cond,x) for x in self.ps.values()) >= int(dict(v)['value'])
        if k in ('has_building','province_id','owned_by','capital','area','region','tag',
                 'has_country_modifier','mission_completed'):
            return p.get(k) == v
        if k in ('has_port','has_adm_advisor_3') or k.endswith('_building_trigger'):
            return p.get(k,False) == (v=='yes')
        if k in ('development','num_of_buildings_in_province','base_production','num_of_heavy_ship',
                 'local_autonomy','adm_tech','stability','num_of_light_ship'):
            return p.get(k,0) >= float(v)
        raise AssertionError(('unexpected province trigger', k, v))

    def province(self,p,**kw):
        q = dict(province_id=p,owned_by='ROOT')
        q.update(kw)
        self.ps[p] = q
        return q

    def check(self,title,ok,highlight):
        self.count += 1
        m = by_title[title]
        assert self.test(m['trigger'],self.root) == ok, (title,ok)
        actual = {p for p,v in self.ps.items() if self.test(m['provinces_to_highlight'],v)}
        assert actual == set(highlight), (title,actual,highlight)


errors = []
check_tea(mod, errors)
assert not errors, errors
z = Provinces()
prod = ['4965','2169','5053','689']
markets = ['699','5059','2184','2183','5060','5004']
for i in prod+markets:
    z.province(i,base_production=5 if i in prod else 1,has_building='marketplace')
z.province('99999')
for i in prod+markets:
    row = z.ps[i]
    row['has_building'] = ''
    z.check('再起茶马',False,[i])
    for tier in ['marketplace','trade_depot','stock_exchange']:
        row['has_building'] = tier
        z.check('再起茶马',True,[])
    if i in prod:
        row['base_production'] = 4
        z.check('再起茶马',False,[i])
        row['base_production'] = 5

z.ps.clear()
ports = ['685','684','4975','4968','1822','4969']
for i in ports+['2145','4233']:
    z.province(i,has_port=i!='2145',has_building='coastal_defence' if i in ports else '')
z.root.update(num_of_heavy_ship=20, has_country_modifier='haijin_policy_modifier')
fort = z.ps['2145']
z.check('整饬倭寇',False,['2145'])
fort['has_fort_building_trigger'] = True
z.check('整饬倭寇',True,[])
fort['has_port'] = True
z.check('整饬倭寇',False,['2145'])
for i in ['2145']+ports:
    p = z.ps[i]
    p.update(has_fort_building_trigger=True, has_building='')
    z.check('整饬倭寇',False,[i])
    for tier in ['naval_battery','coastal_defence']:
        p['has_building'] = tier
        z.check('整饬倭寇',True,[])
z.raiders = [{'tag':'PIR'}]
for i in ['4233','684','685']:
    for share in [0.009,0.01]:
        z.ps[i]['privateer'] = share
        z.check('整饬倭寇',i=='685' or share<0.01,[])
    z.ps[i]['privateer'] = 0
z.root.update(num_of_heavy_ship=19)
z.check('整饬倭寇',False,[])

z.ps.clear()
z.root.update(has_adm_advisor_3=True, adm_tech=10, stability=2, num_of_light_ship=25)
for i in ['1816','1821']:
    z.province(i, development=25, has_tax_building_trigger=True)
z.check('四书',True,[])
for i in z.ps:
    z.ps[i]['development'] = 24
    z.check('四书',False,[i])
    z.ps[i].update(development=49,num_of_buildings_in_province=4)
z.check('两都悬滞',False,['1816','1821'])
z.ps['1821']['development'] = 50
z.check('两都悬滞',False,['1816'])
z.ps['1816']['num_of_buildings_in_province'] = 5
z.check('两都悬滞',True,[])
z.root['capital'] = '1'
z.check('两都悬滞',False,['1816','1821'])

for title,n,attrs,change,outside in [
    ('洞庭粮仓',5,dict(area='changsha_area',has_production_building_trigger=True,base_production=5),
     dict(base_production=4),dict(area='elsewhere')),
    ('复兴社学',25,dict(region='xinan_region',has_tax_building_trigger=True,local_autonomy=24.99),
     dict(local_autonomy=25),dict(region='elsewhere')),
    ('文教之盛',6,dict(has_building='university'),dict(has_building=''),dict(owned_by='OTHER')),
    ('再起海运',8,dict(has_port=True,has_trade_building_trigger=True),
     dict(has_trade_building_trigger=False),dict(has_port=False)),
    ('疏通珠江',4,dict(area='zhaoqing_area',has_trade_building_trigger=True),
     dict(has_trade_building_trigger=False),dict(area='elsewhere')),
]:
    z.ps.clear()
    for i in range(n): z.province(str(i),**attrs)
    if title=='疏通珠江': z.province('667',development=20)
    z.province('other',**{**attrs, **change, **outside})
    z.province('foreign',**attrs)['owned_by']='OTHER'
    z.province('spare',**{**attrs,**change})
    z.check(title,True,[])
    z.ps['0'].update(change)
    z.check(title,False,['0','spare'])
    z.ps['spare'].update(attrs)
    z.check(title,True,[])
    if title=='疏通珠江':
        z.ps['667']['development'] = 19
        z.check(title,False,['667'])
print(f'Province predicates: {z.count} cases for tea, forts, privateers, schools, regional limits and both capitals')

# Match each of the four secular rulings to its own task effect, including
# reward currency. The book path (fifth ruling) is traversed above.
for j, branch in enumerate([
    ('严查漂没', ('一条鞭法','add_adm_power',15), ('再起海运','add_dip_power',15)),
    ('右文抑武？', ('新式武科','add_adm_power',20), ('新式武科','add_mil_power',20)),
    ('改革海禁', ('再起海运','add_years_of_income',.05), ('再下西洋','add_navy_tradition',5)),
    ('票拟相权？', ('章奏考满','add_adm_power',15), ('督抚三司','change_government_reform_progress',10)),
],1):
    prefix = f'forge_branch_{j}'
    event = prefix+'.1'
    assert any(k=='country_event' and dict(v)['id']==event for k,v in walk(by_title[branch[0]]['effect']))
    marks = [prefix+'_route_'+str(i) for i in [1,2]]
    for i,(title, action, amount) in enumerate(branch[1:]):
        m = Model()
        m.f.add(marks[1-i])
        take(m,event,i)
        assert m.f.intersection(marks) == {marks[i]}
        reward = [clause for clause in values(by_title[title]['effect'],'if')
                  if ('has_country_flag',marks[i]) in dict(clause)['limit']]
        assert len(reward)==1 and float(dict(reward[0])[action])==amount
        assert m.check(dict(reward[0])['limit'])
        m.f.discard(marks[i])
        assert not m.check(dict(reward[0])['limit'])

decisions = dict(dict(tree('decisions/zz_lixue_schools_decisions.txt'))['country_decisions'])
reopen = dict(decisions['lixue_book_reopen'])
assert ('tag','MNG') in reopen['potential']
need = next(key for key in missions if loc[key+'_title']=='本朝做注')
assert ('mission_completed',need) in reopen['potential']
other = [(k,v) for k,v in reopen['potential'] if k not in ('tag','mission_completed')]
w = Model()
assert w.check(other)
w.do(reopen['effect'])
assert not w.check(other)
next_choice(w,book(1),0,2)
assert not w.check(other)
for x in [-76,-75,-74,74,75,76]:
    w = Model()
    w.owned.add('shinto')
    w.v['lixue_qiancheng'] = x
    assert w.check(dict(decisions['lixue_fuse_now'])['allow']) == (x <= -75)
    allowed = dict(decisions['lixue_convert_now'])['allow']
    assert ('lixue_can_convert_local','yes') in allowed
    assert w.check([(k,v) for k,v in allowed if k!='lixue_can_convert_local']) == (x>=75)

for study, sign in [('chunqiu',1), ('li',-1)]:
    a = [c for c in values(dict(events['lixue.1'])['immediate'],'if')
         if ('lixue_reveres_'+study,'yes') in dict(c)['limit']]
    assert len(a)==1
    for tier in ['', '_up']:
        w = Model()
        w.cl = 'lixue_jing_'+study+tier
        w.do([('if',a[0])])
        assert w.v['lixue_yishi'] == sign
for key in [5,6,8,9,10]:
    for option in range(len(values(events[book(key)],'option'))):
        w = Model()
        take(w,book(key),option)
        assert w.religion == 'confucianism' and 'lixue_harmonized_mahayana' in w.f
        assert 'lixue_book_fixed' not in w.f
print('Follow-ups: 8 secular rewards, 5 pre-ruling cases, reopen guard and decision thresholds OK')
print('PASS (script model, no game runtime)')
