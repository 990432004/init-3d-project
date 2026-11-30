#!/usr/bin/env python3
"""Generate a stand-alone 3D project from the bundled Markdown templates."""

import argparse
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import re
import shutil
import subprocess
import sys


TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "project"
BEIJING = timezone(timedelta(hours=8))


def initialize_git(target):
    if not shutil.which("git"):
        raise ValueError("找不到 Git。安装 Git 后重试，或按项目需要使用 --no-git。")

    ancestor = next(path for path in (target, *target.parents) if path.is_dir())
    result = subprocess.run(
        ["git", "-C", str(ancestor), "rev-parse", "--show-toplevel"],
        capture_output=True, text=True,
    )
    if result.returncode == 0:
        root = Path(result.stdout.strip()).resolve()
        if root != target:
            raise ValueError(f"目标位于上级 Git 仓库 {root}。沿用上级仓库时使用 --no-git。")
        return "沿用已有本地 Git 仓库。"

    if (target / ".git").exists():
        raise ValueError("目标已有 Git 元数据，Git 无法识别该仓库。请先检查仓库状态。")

    subprocess.run(["git", "init", "-b", "main", str(target)], check=True)
    return "已初始化本地 Git 仓库，初始分支为 `main`。"


def render_tree(source_root, destination, values):
    for source in sorted(source_root.rglob("*")):
        if not source.is_file():
            continue
        relative = source.relative_to(source_root).as_posix().replace("{{DATE}}", values["DATE"])
        output = destination / relative
        output.parent.mkdir(parents=True, exist_ok=True)
        content = re.sub(r"\{\{([A-Z_]+)\}\}", lambda match: values[match[1]],
                         source.read_text(encoding="utf-8"))
        with output.open("x", encoding="utf-8", newline="\n") as file:
            file.write(content)


def generate(target, name, changed, use_git, modules):
    allowed = {".git", ".DS_Store"}
    if target.exists() and (
        not target.is_dir() or any(item.name not in allowed for item in target.iterdir())
    ):
        raise ValueError(f"目标目录已有内容，请核对后补齐所需文件：{target}")

    if not TEMPLATE.is_dir():
        raise ValueError(f"缺少项目模板：{TEMPLATE}")

    git_state = initialize_git(target) if use_git else "按本次项目设置生成骨架，Git 状态由项目核对。"
    target.mkdir(parents=True, exist_ok=True)
    values = {"PROJECT_NAME": name, "DATE": changed, "GIT_STATE": git_state}
    render_tree(TEMPLATE, target, values)
    for module in modules or ["模块示例"]:
        note = ("本页为初始设计草稿，范围随关联需求确认。" if modules else
                "本目录示范模块设计的组织方式。确定实际模块后可按其名称建立目录。")
        fields = dict(values, MODULE=module, MODULE_NOTE=note)
        render_tree(TEMPLATE.parent / "module", target / "01-文档" / "01-设计文档" / module, fields)
    catalog = target / "02-代码" / "工具" / "文档索引.py"
    subprocess.run([sys.executable, str(catalog), "--write", "--date", changed, "--iteration", "I001"], check=True)
    print(f"项目骨架已生成：{target}")
    print(git_state)


def main():
    parser = argparse.ArgumentParser(description="初始化三维项目目录、文档与本地 Git 基线")
    parser.add_argument("target", nargs="?", help="用户明确指定的项目根目录，可为待创建的路径")
    parser.add_argument("--name", help="项目显示名称，默认使用目录名")
    parser.add_argument("--date", type=date.fromisoformat,
                        default=datetime.now(BEIJING).date(), metavar="YYYY-MM-DD")
    parser.add_argument("--no-git", action="store_true", help="生成文件并沿用项目的 Git 设置")
    parser.add_argument("--module", action="append", default=[], metavar="功能模块名",
                        help="创建模块设计目录、索引和说明。多个模块可重复传入")
    args = parser.parse_args()
    if not args.target or not args.target.strip():
        parser.error("请先创建项目根目录，并提供完整路径。已有目录时，可直接提供该目录的路径。")
    modules = [name.strip() for name in args.module]
    for module in modules:
        if (not module or module.startswith(".") or module.casefold() == "readme.md"
                or module.endswith(".") or re.search(r'[<>:"/\\|?*\x00-\x1f]', module)):
            parser.error(f"无效的功能模块目录名：{module!r}")
    if len({m.casefold() for m in modules}) != len(modules):
        parser.error("功能模块名称重复。")

    target = Path(args.target).expanduser().resolve()
    name = (args.name if args.name is not None else target.name).strip()
    if not name or len(name.splitlines()) != 1:
        parser.error("项目名称应为一行非空文本。")
    try:
        generate(target, name, args.date.isoformat(), not args.no_git, modules)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
