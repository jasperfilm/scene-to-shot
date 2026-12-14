"""Explicit, read-only source location. Python 3.9+, standard library only."""

import argparse
import csv
import json
import re
from pathlib import Path, PureWindowsPath


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe_file(path, extensions):
    require(not any(p.is_symlink() for p in [path, *path.parents]), "拒绝符号链接")
    require(path.suffix.lower() in extensions and path.is_file(), "文件类型或位置无效")
    return path


def sources(path):
    path = path.expanduser().absolute()
    # Accept a mounted library via a user-selected directory alias, never a linked file.
    path = path.parent.resolve(strict=True) / path.name
    safe_file(path, {".txt", ".md", ".csv"})
    if path.suffix.lower() != ".csv":
        return [("", path.stem, path)]
    result = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream)
        for row in rows:
            group, title, name = [
                str(row.get(a) or row.get(b) or "").strip()
                for a, b in (
                    ("分类", "category"),
                    ("书名", "title"),
                    ("文本文件", "path"),
                )
            ]
            require(group and name and title, "清单缺少分类、书名或相对路径")
            require(
                not PureWindowsPath(name).drive
                and not name.startswith(("/", "\\"))
                and ".." not in PureWindowsPath(name).parts,
                "清单路径越界",
            )
            child = path.parent / name
            require(
                child.resolve().is_relative_to(path.parent.resolve()), "清单路径越界"
            )
            result.append((group, title, safe_file(child, {".txt", ".md"})))
    require(result, "清单没有有效记录")
    return result


def run(a):
    require(1 <= a.limit <= 100, "行号上限应为 1 到 100")
    require(
        sum([a.list, a.lines is not None, a.term is not None]) == 1,
        "请选择列目录、定位或核读其中一项",
    )
    require(not (a.count_only or a.regex) or a.term is not None, "计数或正则须有检索词")
    selected = [
        (i, g, t, p)
        for i, (g, t, p) in enumerate(sources(a.source), 1)
        if (a.id is None or a.id == i)
        and g.startswith(a.group)
        and a.book.casefold() in t.casefold()
    ]
    require(selected, "没有符合筛选条件的记录")
    if a.lines is not None:
        require(a.id is not None and len(selected) == 1, "核读须指定 --id")
        require(re.fullmatch(r"[0-9]+:[0-9]+", a.lines), "范围格式应为 起:止")
        start, end = map(int, a.lines.split(":"))
        require(1 <= start <= end < start + 5, "一次核读 1 到 5 行")
        with selected[0][3].open(encoding="utf-8-sig") as stream:
            window = []
            for i, line in enumerate(stream, 1):
                if i >= start:
                    value = line.rstrip("\r\n")
                    window.append(
                        {"line": i, "text": value[:240], "truncated": len(value) > 240}
                    )
                if i == end:
                    break
        require(len(window) == end - start + 1, "范围超出文件")
        return {"id": a.id, "local_review": window}
    if not a.list:
        require(
            a.term.strip() and not any(c in a.term for c in "\n\r"),
            "检索词需为非空单行",
        )
        pattern = re.compile(a.term if a.regex else re.escape(a.term), re.IGNORECASE)
        require(not pattern.search(""), "禁止空匹配")
    results = []
    for i, group, title, path in selected:
        item = {"id": i}
        if a.titles:
            item.update(title=title, category=group)
        if not a.list:
            count, matches, numbers = 0, 0, []
            with path.open(encoding="utf-8-sig") as stream:
                for line_no, line in enumerate(stream, 1):
                    n = sum(
                        m.end() > m.start()
                        for m in pattern.finditer(line.rstrip("\r\n"))
                    )
                    if n:
                        count += n
                        matches += 1
                        if not a.count_only and len(numbers) < a.limit:
                            numbers.append(line_no)
            if not count:
                continue
            item.update(occurrences=count, matching_lines=matches)
            if not a.count_only:
                item["lines"] = numbers
        results.append(item)
    return {"scanned": len(selected), "returned": len(results), "results": results}


def main():
    ap = argparse.ArgumentParser(
        description="本地 UTF-8 单文件或 CSV 定位。只有 --lines 会输出正文。"
    )
    ap.add_argument("source", type=Path)
    ap.add_argument("term", nargs="?")
    ap.add_argument("--class", dest="group", default="")
    ap.add_argument("--book", default="")
    ap.add_argument("--id", type=int)
    ap.add_argument("--limit", type=int, default=20, help="每份资料显示的最大行号数量")
    for flag in ("list", "titles", "count-only", "regex"):
        ap.add_argument("--" + flag, action="store_true")
    ap.add_argument("--lines", metavar="START:END")
    try:
        result = run(ap.parse_args())
    except (re.error, OverflowError, RecursionError):
        ap.error("无效或过于复杂的表达式")
    except (OSError, UnicodeError, csv.Error, RuntimeError):
        ap.error("文件读取失败，请检查权限、UTF-8 编码和清单")
    except ValueError as e:
        ap.error(str(e))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
