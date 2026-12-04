# -*- coding: utf-8 -*-
"""重整 include 顺序：自身头文件 → C++ 系统头 → 其他项目头。"""
import glob
import io
import os
import re

BASE = r"D:\软件工程\lab1\lab3\code"


def reorder(path):
    src = io.open(path, encoding="utf-8").read()
    lines = src.split("\n")
    indices = [i for i, line in enumerate(lines) if line.startswith("#include")]
    if not indices:
        return False

    includes = [lines[i].strip() for i in indices]
    angle = sorted(h for h in includes if "<" in h)
    quoted = sorted(h for h in includes if '"' in h)

    stem = os.path.splitext(os.path.basename(path))[0]
    own = [h for h in quoted if os.path.splitext(os.path.basename(h.split('"')[1]))[0] == stem]
    others = [h for h in quoted if h not in own]

    ordered = own + angle + others
    if ordered == includes:
        return False

    first = indices[0]
    for offset, i in enumerate(indices):
        lines[i] = None  # type: ignore[call-overload]
    # 从后往前删，保证索引有效
    for i in reversed(indices):
        del lines[i]
    lines[first:first] = ordered

    io.open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    return True


def main():
    changed = []
    for pattern in ("src/*.cpp", "include/trade/*.hpp", "tests/*.cpp", "tests/*.hpp"):
        for path in glob.glob(os.path.join(BASE, pattern.replace("/", os.sep))):
            if reorder(path):
                changed.append(os.path.relpath(path, BASE))
    print("重排文件数:", len(changed))
    for name in sorted(changed):
        print("  ", name)


if __name__ == "__main__":
    main()
