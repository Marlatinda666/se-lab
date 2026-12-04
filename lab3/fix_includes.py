# -*- coding: utf-8 -*-
"""读取 cpplint 的 include_what_you_use 提示，自动补齐缺失的标准库头文件。"""
import io
import os
import re
import subprocess
import sys

BASE = r"D:\软件工程\lab1\lab3\code"
PY = sys.executable

HEADER_OF = {
    "string": "<string>",
    "vector": "<vector>",
    "map": "<map>",
    "utility": "<utility>",
    "move": "<utility>",
    "sstream": "<sstream>",
    "algorithm": "<algorithm>",
    "cstdint": "<cstdint>",
    "memory": "<memory>",
    "unordered_map": "<unordered_map>",
}


def run_cpplint():
    cmd = [PY, "-m", "cpplint", "--recursive", "--quiet", "--linelength=100",
           "--filter=-legal/copyright", "include", "src", "tests"]
    out = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    return out.stdout + out.stderr


def parse_missing(text):
    missing = {}
    for line in text.splitlines():
        m = re.match(r"(.+?):(\d+):\s+Add #include <(\w+)> for", line)
        if m:
            path, _, header = m.group(1), m.group(2), m.group(3)
            missing.setdefault(os.path.join(BASE, path), set()).add("<" + header + ">")
    return missing


def insert_includes(path, headers):
    src = io.open(path, encoding="utf-8").read()
    lines = src.split("\n")
    # 找到最后一个 #include 行的位置
    last = -1
    for i, line in enumerate(lines[:60]):
        if line.startswith("#include"):
            last = i
    if last < 0:
        return False
    added = []
    for header in sorted(headers):
        if header in src:
            continue
        added.append("#include " + header)
    if not added:
        return False
    lines[last + 1:last + 1] = added
    io.open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    return True


def main():
    for round_index in range(4):
        report = run_cpplint()
        missing = parse_missing(report)
        if not missing:
            print("第 %d 轮：没有缺失的 include" % (round_index + 1))
            break
        touched = 0
        for path, headers in missing.items():
            if insert_includes(path, headers):
                touched += 1
        print("第 %d 轮：补齐 %d 个文件" % (round_index + 1, touched))
        if touched == 0:
            break
    print(run_cpplint().strip().splitlines()[-1] if run_cpplint().strip() else "no output")


if __name__ == "__main__":
    main()
