"""一次性脚本：以参考编译包 forge_mng_missions.txt 为基底，
只替换 16 个已实现节点的 trigger/effect/ai_weight/provinces_to_highlight 四个子块。
其它内容（series 结构、slot、position、分支 potential、icon、required_missions）一字不动。
"""
import re, json, subprocess, sys, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = r"C:\Users\MI\Desktop\eu4mod本地\EU4_新的任务树\eu4_forge_forge_mng_missions\missions\forge_mng_missions.txt"
JSON = r"C:\Users\MI\Desktop\eu4mod本地\EU4_新的任务树\eu4_forge_forge_mng_missions\project.eu4tree.json"
OUT = os.path.join(ROOT, "src", "missions", "missions", "zz_lixue_missions_forge.txt")


def sc(s):
    i = s.find('#')
    return s if i < 0 else s[:i]


def block_at(text, start):
    """从 start（含 '{'）找到匹配闭合，返回 [start, end) 的绝对下标。
    按行剥离注释后再计数，避免注释里的花括号干扰。"""
    d = 0
    pos = start
    for line in text[start:].splitlines(keepends=True):
        clean = sc(line)
        d += clean.count('{') - clean.count('}')
        pos += len(line)
        if d == 0:
            return start, pos
    raise ValueError('unclosed at %d' % start)


def grab_field(block, name):
    m = re.search(r'^\t\t' + re.escape(name) + r' = \{', block, re.M)
    if not m:
        return None
    a, b = block_at(block, m.start())
    return block[a:b]


# --- 我们的 16 个任务块（从干净源文件提取）---
def decode_loc(path):
    o = subprocess.run([sys.executable, os.path.join(ROOT, 'tools', 'eu4_loc.py'),
                        'decode', path], capture_output=True, text=True,
                       encoding='utf-8', errors='replace').stdout
    r = {}
    for line in o.splitlines():
        m = re.match(r'\s*([\w]+):\d+\s+"(.*)"', line)
        if m:
            r[m.group(1)] = m.group(2)
    return r


d = json.load(open(JSON, encoding='utf-8'))
byname = {m['names']['l_english']: m for m in d['trees'][0]['missions']}
loc_o = decode_loc(os.path.join(ROOT, '_local', 'zz_lixue_oir_l_english.yml'))
loc_s = decode_loc(os.path.join(ROOT, '_local', 'zz_lixue_sw_l_english.yml'))

ours = {}   # forge id -> 我们的任务块原文
sources = [
    (os.path.join(ROOT, 'src', 'missions', 'missions', 'zz_lixue_missions_oir.txt'), loc_o),
    (os.path.join(ROOT, 'src', 'missions', 'missions', 'zz_lixue_missions_sw.txt'), loc_s),
]
for path, loc in sources:
    text = open(path, encoding='utf-8').read()
    for m in re.finditer(r'^\t(lixue_\w+) = \{', text, re.M):
        a, b = block_at(text, m.start())
        block = text[a:b]
        nm = loc.get(m.group(1) + '_title')
        if nm in byname:
            ours[byname[nm]['id']] = (m.group(1), block)
print('已实现节点', len(ours))

# key -> forge id（用于把我们的 required_missions 转成参考 id）
key2forge = {v[0]: k for k, v in ours.items()}

# 提取四个子块，并做机械修正
fields = {}
for fid, (key, block) in ours.items():
    parts = {n: grab_field(block, n) for n in
             ('trigger', 'effect', 'ai_weight', 'provinces_to_highlight')}

    def fix(x):
        if not x:
            return x
        # 我们引用的是 lixue key，参考包用 forge id
        x = re.sub(r'required_missions = \{(.*?)\}',
                   lambda m: 'required_missions = { ' + ' '.join(
                       key2forge.get(t, t) for t in m.group(1).split()) + ' }', x)
        # 原版正确写法：add_trust = { who = X value = N }，不在目标国 scope 内简写
        for tag in ('KAM', 'TIB', 'UTS'):
            x = x.replace('%s = { add_trust = 10 }' % tag,
                          'add_trust = { who = %s value = 10 }' % tag)
        # 原版 add_opinion 只接受具名 modifier，不接受 value
        x = x.replace('add_opinion = { who = ROOT value = 50 }',
                      'add_opinion = { who = ROOT modifier = lixue_oir_three_dharma_king_favor }')
        # 原版字段名是 add_dip_power，不是 add_dip（error.log:561 Unknown effect）
        x = x.replace('add_dip = 100', 'add_dip_power = 100')
        # 三大法王：A1/A2/A3 必须全部满足（用户 2026-11-22 明确），外层 OR -> AND
        if fid == 'forge_task_1n95qn1':
            x = x.replace('\t\t\tOR = {', '\t\t\tAND = {', 1)
        return x
    fields[fid] = {n: fix(v) for n, v in parts.items()}

# --- 在参考包基底上，只替换这四个子块 ---
# 收集所有 (起点, 终点, 新块)，按起点倒序应用，避免行号/下标漂移
ref = open(REF, encoding='utf-8').read()
edits = []
for m in re.finditer(r'^\t(\w+) = \{', ref, re.M):
    fid = m.group(1)
    if fid not in fields:
        continue
    a, b = block_at(ref, m.start())
    block = ref[a:b]
    new = block
    for name, repl in fields[fid].items():
        if not repl:
            continue
        mm = re.search(r'^\t\t' + re.escape(name) + r' = \{', new, re.M)
        if not mm:
            # 参考块没有这个字段（如 provinces_to_highlight / ai_weight），插到 effect 块之后
            if name in ('ai_weight', 'provinces_to_highlight'):
                em = re.search(r'^\t\teffect = \{', new, re.M)
                if em:
                    ea, eb = block_at(new, em.start())
                    new = new[:eb] + '\n' + repl + new[eb:]
            continue
        na, nb = block_at(new, mm.start())
        new = new[:na] + repl + new[nb:]
    if new != block:
        edits.append((a, b, new))
# 倒序应用
for a, b, new in sorted(edits, reverse=True):
    ref = ref[:a] + new + ref[b:]
print('填充', len(edits))

# --- 错位修正：把 3 个节点从分支 series 移到对应 slot 的主 series ---
# 原因：同 slot 多 series 在面板里首尾相接堆叠，分支 series 里的节点会被排到树底部，
# 与参考工坊预览（按 JSON col/row）不一致。移到主 series 后 position 生效。
MOVES = {
    'forge_task_1w3bsnt': 'forge_mng_1_forge_4_2',   # 征伐瓦剌 c4r1
    'forge_task_1rw21kb': 'forge_mng_1_forge_4_2',   # 确立王化 c4r5
    'forge_task_1botbzc': 'forge_mng_1_forge_5_6',   # 元统之论 c5r4
    'forge_task_prf54x': 'forge_mng_1_forge_2_1',    # 理在何方 c2r16
}
extracted = {}
for fid in MOVES:
    m = re.search(r'^\t' + fid + r' = \{', ref, re.M)
    a, b = block_at(ref, m.start())
    extracted[fid] = (a, b, ref[a:b])
for fid in sorted(extracted, key=lambda k: extracted[k][0], reverse=True):
    a, b, _ = extracted[fid]
    ref = ref[:a] + ref[b:]
for fid, target in MOVES.items():
    block = extracted[fid][2]
    pos = int(re.search(r'position = (\d+)', block).group(1))
    sm = re.search(r'^' + target + r' = \{', ref, re.M)
    _, se = block_at(ref, sm.start())
    seg = ref[sm.start():se]
    inserts = None
    for m in re.finditer(r'^\t(\w+) = \{', seg, re.M):
        _, eb = block_at(seg, m.start())
        pm = re.search(r'position = (\d+)', seg[m.start():eb])
        if pm and int(pm.group(1)) > pos:
            inserts = sm.start() + m.start()
            break
    if inserts is None:
        inserts = se - 2
    ref = ref[:inserts] + block + ref[inserts:]
print('错位修正移动', len(MOVES), '个节点')

open(OUT, 'w', encoding='utf-8', newline='\n').write(ref)

# --- 迁移已完成任务的中文描述到 forge loc 明文源 ---
FORGE_LOC = os.path.join(ROOT, '_local', 'zz_forge_l_english.yml')
ours_desc = {}
for path, loc in sources:
    for k, v in loc.items():
        if k.endswith('_title') and k.startswith('lixue_') and v in byname:
            desc = loc.get(k[:-6] + '_desc', '')
            if desc:
                ours_desc[byname[v]['id']] = desc
loc_text = open(FORGE_LOC, encoding='utf-8-sig').read()
migrated = 0
for fid, desc in ours_desc.items():
    pat = re.compile(r'^(\s*' + re.escape(fid) + r'_desc:0\s+")([^"]*)(")', re.M)
    m = pat.search(loc_text)
    if m and not m.group(2).strip():
        loc_text = loc_text[:m.start(2)] + desc + loc_text[m.end(2):]
        migrated += 1
open(FORGE_LOC, 'w', encoding='utf-8-sig', newline='\n').write(loc_text)
print('迁移描述', migrated, '条')
print('写出', OUT, '行数', len(ref.splitlines()))
