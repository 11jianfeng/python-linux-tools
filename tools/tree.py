#!/usr/bin/env python3
"""pytree - 一个类似 tree 命令的目录树查看工具"""

import argparse
import os
import sys
from pathlib import Path

# ANSI 颜色
class Color:
    RESET = "\033[0m"
    DIR = "\033[1;34m"       # 粗体蓝
    EXEC = "\033[1;32m"      # 粗体绿
    LINK = "\033[1;36m"      # 粗体青
    ARCHIVE = "\033[1;31m"   # 粗体红
    IMAGE = "\033[1;35m"     # 粗体品红
    CODE = "\033[1;33m"      # 粗体黄
    NORMAL = ""

# 文件扩展名分类
EXT_CATEGORY = {
    ".py": Color.CODE, ".js": Color.CODE, ".ts": Color.CODE,
    ".c": Color.CODE, ".cpp": Color.CODE, ".h": Color.CODE,
    ".java": Color.CODE, ".go": Color.CODE, ".rs": Color.CODE,
    ".sh": Color.CODE, ".rb": Color.CODE, ".php": Color.CODE,
    ".zip": Color.ARCHIVE, ".tar": Color.ARCHIVE, ".gz": Color.ARCHIVE,
    ".bz2": Color.ARCHIVE, ".xz": Color.ARCHIVE, ".7z": Color.ARCHIVE,
    ".rar": Color.ARCHIVE, ".deb": Color.ARCHIVE, ".apk": Color.ARCHIVE,
    ".png": Color.IMAGE, ".jpg": Color.IMAGE, ".jpeg": Color.IMAGE,
    ".gif": Color.IMAGE, ".svg": Color.IMAGE, ".webp": Color.IMAGE,
}


def colorize(text: str, color: str, enabled: bool) -> str:
    return f"{color}{text}{Color.RESET}" if enabled else text


def get_file_color(path: Path) -> str:
    """根据文件类型返回颜色"""
    if path.is_symlink():
        return Color.LINK
    if path.is_file() and os.access(path, os.X_OK):
        return Color.EXEC
    return EXT_CATEGORY.get(path.suffix.lower(), Color.NORMAL)


def matches_any(name: str, patterns: list[str]) -> bool:
    """简单的通配符匹配（支持 * 和 ?）"""
    import fnmatch
    return any(fnmatch.fnmatch(name, p) for p in patterns)


def scan_tree(root: Path, args, color: bool, prefix: str = "",
               stats: dict = None, depth: int = 0):
    """递归打印目录树"""
    if stats is None:
        stats = {"dirs": 0, "files": 0}

    if depth > args.level:
        return stats

    try:
        entries = sorted(
            root.iterdir(),
            key=lambda p: (not p.is_dir(), p.name.lower())
        )
    except PermissionError:
        print(f"{prefix}{colorize('[权限不足]', Color.ARCHIVE, color)}")
        return stats

    # 过滤隐藏文件和排除模式
    if not args.all:
        entries = [e for e in entries if not e.name.startswith(".")]
    if args.exclude:
        entries = [e for e in entries if not matches_any(e.name, args.exclude)]

    if args.dirs_only:
        entries = [e for e in entries if e.is_dir()]

    # 限制每层显示数量
    count = len(entries)
    if args.limit and count > args.limit:
        entries = entries[:args.limit]

    for i, entry in enumerate(entries):
        is_last = (i == len(entries) - 1) and not (args.limit and count > args.limit)
        connector = "└── " if is_last else "├── "
        extension = "    " if is_last else "│   "

        if entry.is_dir() and not entry.is_symlink():
            stats["dirs"] += 1
            name = entry.name + "/"
            display = colorize(name, Color.DIR, color)
            # 检测是否为符号链接目录，避免无限递归
            print(f"{prefix}{connector}{display}")
            scan_tree(entry, args, color, prefix + extension, stats, depth + 1)
        else:
            stats["files"] += 1
            display = colorize(entry.name, get_file_color(entry), color)
            if entry.is_symlink():
                try:
                    target = os.readlink(entry)
                    display += colorize(f" -> {target}", Color.LINK, color)
                except OSError:
                    pass
            print(f"{prefix}{connector}{display}")

    # 显示被省略的条目
    if args.limit and count > args.limit:
        remaining = count - args.limit
        print(f"{prefix}└── {colorize(f'... 还有 {remaining} 项', Color.NORMAL, color)}")

    return stats


def main():
    parser = argparse.ArgumentParser(
        description="以树形结构显示目录内容（类似 tree 命令）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("path", nargs="?", default=".", help="目录路径（默认当前目录）")
    parser.add_argument("-L", "--level", type=int, default=10,
                        help="最大递归深度（默认 10）")
    parser.add_argument("-a", "--all", action="store_true",
                        help="显示隐藏文件（以 . 开头）")
    parser.add_argument("-d", "--dirs-only", action="store_true",
                        help="只显示目录")
    parser.add_argument("-I", "--exclude", nargs="+", metavar="PATTERN",
                        help="排除匹配的通配符模式，例如 '*.pyc' 'node_modules'")
    parser.add_argument("--limit", type=int, default=0,
                        help="每层最多显示多少个条目（默认不限）")
    parser.add_argument("--no-color", action="store_true",
                        help="禁用彩色输出")
    parser.add_argument("--no-stats", action="store_true",
                        help="不显示统计信息")
    args = parser.parse_args()

    root = Path(args.path).resolve()
    if not root.exists():
        print(f"错误：路径不存在: {root}", file=sys.stderr)
        sys.exit(1)
    if not root.is_dir():
        print(f"错误：不是一个目录: {root}", file=sys.stderr)
        sys.exit(1)

    # 是否启用颜色：手动关闭 or 非终端环境
    color = not args.no_color and sys.stdout.isatty()

    print(colorize(str(root), Color.DIR, color))

    stats = scan_tree(root, args, color)

    if not args.no_stats:
        suffix = "" if stats["dirs"] == 1 else "ies" if stats["dirs"] else "ies"
        dir_word = "directory" if stats["dirs"] == 1 else "directories"
        file_word = "file" if stats["files"] == 1 else "files"
        print(f"\n{stats['dirs']} {dir_word}, {stats['files']} {file_word}")


if __name__ == "__main__":
    main()