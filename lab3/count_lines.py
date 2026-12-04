# -*- coding: utf-8 -*-
"""统计 lab3 代码规模：总行数 / 有效行 / 文件数。"""
import glob
import os

BASE = r"D:\软件工程\lab1\lab3\code"
groups = [
    ("include (头文件)", os.path.join(BASE, "include", "**", "*.hpp")),
    ("src (实现)", os.path.join(BASE, "src", "*.cpp")),
    ("tests (测试)", os.path.join(BASE, "tests", "*.cpp")),
    ("tests (夹具)", os.path.join(BASE, "tests", "*.hpp")),
]

total_lines = 0
total_code = 0
print("{:<18}{:>6}{:>10}{:>12}".format("分类", "文件数", "总行数", "有效代码行"))
print("-" * 46)
for name, pattern in groups:
    files = glob.glob(pattern, recursive=True)
    lines = 0
    code = 0
    for path in files:
        for line in open(path, encoding="utf-8"):
            lines += 1
            stripped = line.strip()
            if stripped and not stripped.startswith("//"):
                code += 1
    total_lines += lines
    total_code += code
    print("{:<18}{:>6}{:>10}{:>12}".format(name, len(files), lines, code))
print("-" * 46)
print("{:<18}{:>6}{:>10}{:>12}".format("合计", "", total_lines, total_code))
