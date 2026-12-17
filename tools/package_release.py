"""Build and verify release artifacts from the generated mod directory."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

from mission_stats import parse, strip_comments, tokens


ROOT = Path(__file__).resolve().parents[1]
MOD = ROOT / "mod"
FORTS = ROOT / "data/starting_forts.json"
TRADE_CENTERS = ROOT / "data/starting_trade_centers.json"
PINS = ROOT / "data/pinned_ids.json"
MISSION = Path("missions/zz_lixue_missions_forge.txt")
TEA_TASK = "forge_task_1kvvbk7"


def inventory(folder):
    if not folder.is_dir():
        raise ValueError(f"目录不可用：{folder}")
    return {
        file.relative_to(folder).as_posix(): sha256(file.read_bytes()).hexdigest()
        for file in folder.rglob("*") if file.is_file()
    }


def compare_files(expected, actual, errors):
    for label, names in (
        ("缺少文件", expected.keys() - actual.keys()),
        ("多出文件", actual.keys() - expected.keys()),
        ("SHA-256 不同", {name for name in expected.keys() & actual.keys()
                         if expected[name] != actual[name]}),
    ):
        errors.extend(f"{label}：{name}" for name in sorted(names))


def clauses(path):
    # Some game-ready values use EU4's Chinese encoding. Latin-1 preserves
    # the ASCII keys and structure without dropping any input bytes.
    return parse(tokens(strip_comments(path.read_bytes().decode("latin-1"))))[0]


def check_tea(folder, errors):
    tree = clauses(folder / MISSION)
    tasks = [dict(body) for _, series in tree if isinstance(series, list)
             for key, body in series if key == TEA_TASK and isinstance(body, list)]
    if len(tasks) != 1:
        errors.append(f"再起茶马应有一条任务定义，实际找到 {len(tasks)} 条")
        return
    production = {"4965", "2169", "5053", "689"}
    market_only = {"699", "5059", "2184", "2183", "5060", "5004"}
    market = [("OR", [("has_building", building) for building in
                      ("marketplace", "trade_depot", "stock_exchange")])]
    with_production = [("base_production", "5"), *market]
    expected = {pid: with_production for pid in production}
    expected.update({pid: market for pid in market_only})
    trigger = tasks[0].get("trigger", [])
    if len(trigger) != len(expected) or dict(trigger) != expected:
        errors.append("再起茶马条件应为四省生产五并建市场、另六省建市场，含两级升级建筑")

    def group(provinces, condition):
        ids = [("province_id", pid) for pid in provinces]
        return ("AND", [("OR", ids), ("NOT", condition)])

    groups = [group(("4965", "2169", "5053", "689"), [("AND", with_production)]),
              group(("699", "5059", "2184", "2183", "5060", "5004"), market)]
    highlight = tasks[0].get("provinces_to_highlight", [])
    if highlight != [("OR", groups)]:
        errors.append("再起茶马高亮须逐省排除达标地点，四处兼查生产、六处只查市场")


def check_provinces(folder, errors):
    pins = json.loads(PINS.read_text(encoding="utf-8"))["pins"]
    maps = []
    for path in (FORTS, TRADE_CENTERS):
        entries = json.loads(path.read_text(encoding="utf-8"))
        sites = {key: value for key, value in entries.items() if not key.startswith("_")}
        if not sites:
            raise ValueError(f"开局设施配置为空：{path}")
        maps.append({str(pins[key]): (key, value) for key, value in sites.items()})
    forts, centers = maps
    province_ids = forts.keys() | centers.keys()
    histories = {}
    for path in (folder / "history/provinces").glob("*.txt"):
        match = re.match(r"^\d+", path.name)
        if match and match[0] in province_ids:
            histories.setdefault(match[0], []).append(path)
    for pid in sorted(province_ids, key=int):
        paths = histories.get(pid, [])
        if len(paths) != 1:
            errors.append(f"省份 {pid} 应有一份历史文件，实际找到 {len(paths)} 份")
            continue
        # Date blocks can override the initial fields. Apply only dates
        # up to and including the 1444.11.11 bookmark.
        history = clauses(paths[0])
        opening = {key: value for key, value in history if not isinstance(value, list)}
        dated = [(tuple(map(int, key.split("."))), value) for key, value in history
                 if isinstance(value, list) and re.fullmatch(r"\d+\.\d+\.\d+", key)]
        for date, changes in sorted(dated, key=lambda entry: entry[0]):
            if date <= (1444, 11, 11):
                opening.update((key, value) for key, value in changes if not isinstance(value, list))
        if opening.get("owner") != "MNG" or opening.get("is_city") != "yes":
            errors.append(f"省份 {pid} 应为大明开局城市")
        if pid in forts and opening.get("fort_15th") != "yes":
            errors.append(f"缺少开局堡垒：{pid} {forts[pid][0]}")
        if pid in centers and opening.get("center_of_trade") != str(centers[pid][1]):
            name, level = centers[pid]
            errors.append(f"开局贸易中心等级应为 {level}：{pid} {name}")


def verify(folder, expected=None):
    errors = []
    files = inventory(folder)
    if expected is not None:
        compare_files(expected, files, errors)
    for name in ("descriptor.mod", "map/provinces.bmp", MISSION.as_posix()):
        if name not in files or (folder / name).stat().st_size == 0:
            errors.append(f"发布所需文件为空或缺失：{name}")
    if MISSION.as_posix() in files:
        check_tea(folder, errors)
    check_provinces(folder, errors)
    if errors:
        shown = "\n".join(errors[:30])
        raise ValueError(f"{shown}\n发布校验失败，共 {len(errors)} 项")
    print(f"发布校验通过：{len(files)} 个文件，茶马高亮、开局堡垒与贸易中心均符合配置", flush=True)


def descriptor_value(text, field):
    values = re.findall(rf'(?m)^\s*{field}\s*=\s*"([^"\r\n]+)"\s*$', text)
    if len(values) != 1:
        raise ValueError(f"descriptor.mod 应有一项 {field}")
    return values[0]


def package(output, workshop_template):
    for script, options in (("build_module.py", ["--check"]), ("build_loc.py", ["--check"]),
                            ("check_forge.py", ["--check"])):
        subprocess.run([sys.executable, str(ROOT / "tools" / script), *options], check=True)
    verify(MOD)
    descriptor = (MOD / "descriptor.mod").read_text(encoding="utf-8-sig").strip()
    version = descriptor_value(descriptor, "version")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*", version):
        raise ValueError(f"版本号不可用：{version}")
    expected = inventory(MOD)
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".ming-lixue-", dir=output) as temporary:
        staging = Path(temporary)
        if workshop_template:
            folder = staging / "ming_lixue"
            shutil.copytree(MOD, folder)
            template = (workshop_template / "descriptor.mod").read_text(encoding="utf-8-sig")
            item = descriptor_value(template, "remote_file_id")
            if item != "3855011197":
                raise ValueError(f"工坊模板的条目编号应为 3855011197，实际为 {item}")
            name = descriptor_value(template, "name")
            descriptor_value(descriptor, "name")
            workshop_descriptor = re.sub(r'(?m)^[ \t]*name[ \t]*=[ \t]*"[^"\r\n]+"',
                                         lambda _: f'name="{name}"', descriptor, count=1)
            if re.search(r"(?m)^\s*(?:path|archive|remote_file_id)\s*=", workshop_descriptor):
                raise ValueError("本地构建描述文件含路径或工坊注册字段")
            metadata = {
                "descriptor.mod": (workshop_descriptor + f'\nremote_file_id="{item}"\n').encode("utf-8"),
                "thumbnail.png": (workshop_template / "thumbnail.png").read_bytes(),
                "LICENSE": (ROOT / "LICENSE").read_bytes(),
            }
            for relative, content in metadata.items():
                (folder / relative).write_bytes(content)
                expected[relative] = sha256(content).hexdigest()
            verify(folder, expected)
            destination = output / f"ming_lixue_{version}_workshop"
            folder.rename(destination)
        else:
            local_test = version.endswith("-local")
            slug = "ming_lixue_" + re.sub(r"[^A-Za-z0-9]", "_", version) if local_test else "ming_lixue"
            folder = staging / "mod" / slug
            shutil.copytree(MOD, folder)
            verify(folder, expected)
            registration = folder.with_suffix(".mod")
            registration.write_text(descriptor + f'\npath="mod/{slug}"\n', encoding="utf-8")
            readme = staging / "README_CN.txt"
            if local_test:
                readme.write_text(
                    f"Ming Lixue {version} · 三学本地测试包\n"
                    "适用 EU4 1.37.5，需启用 Chinese Language Mod for 1.37。\n"
                    "本机若已装好独立测试播放集，直接使用，不必再解压。\n"
                    "另机安装请在关闭游戏及启动器后，把 mod 目录合并到文档下的 "
                    "Paradox Interactive/Europa Universalis IV/ 中。\n"
                    f"确认 mod/{slug}.mod 指向 mod/{slug}，如有同名目录先另行备份。\n"
                    "另建播放集，启用 Three Schools 本地版与汉化，停用其他明理学版本。\n"
                    "用 1444.11.11 大明独立新档测试。请勿覆盖长期存档。\n",
                    encoding="utf-8-sig",
                )
            else:
                shutil.copyfile(ROOT / "release/install_instructions.txt", readme)
            archive = staging / "bundle.zip"
            prefixes = {f"mod/{slug}/{name}": digest for name, digest in expected.items()}
            for file in (registration, readme):
                prefixes[file.relative_to(staging).as_posix()] = sha256(file.read_bytes()).hexdigest()
            with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
                for name in sorted(prefixes):
                    bundle.write(staging / name, name)
            with ZipFile(archive) as bundle:
                actual = {entry.filename: sha256(bundle.read(entry)).hexdigest()
                          for entry in bundle.infolist()}
                errors = []
                compare_files(prefixes, actual, errors)
                if len(actual) != len(bundle.infolist()):
                    errors.append("ZIP 中有重复条目")
                if errors:
                    raise ValueError("\n".join(errors))
            destination = output / f"ming_lixue_{version}_beta.zip"
            archive.replace(destination)
    print(f"发布产物：{destination}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    build = modes.add_parser("package", help="从完整构建生成 ZIP 或工坊目录")
    build.add_argument("--output", type=Path, default=ROOT / "release")
    build.add_argument("--workshop-template", type=Path)
    check = modes.add_parser("verify", help="校验工坊目录及可选的上传包 SHA-256")
    check.add_argument("folder", type=Path)
    check.add_argument("--reference", type=Path, help="经过校验的上传目录")
    args = parser.parse_args()
    try:
        if args.mode == "package":
            package(args.output.resolve(), args.workshop_template)
        else:
            verify(args.folder, inventory(args.reference) if args.reference else None)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        print(exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
