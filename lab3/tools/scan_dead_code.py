# -*- coding: utf-8 -*-
"""粗粒度死代码扫描：
1) 匿名命名空间里的辅助函数是否被引用；
2) 头文件中声明的方法在 .cpp / tests 中是否有实现之外的引用；
3) 结构体成员是否被读写。
"""
import glob
import os
import re

BASE = r"D:\软件工程\lab1\lab3\code"
SRC = glob.glob(os.path.join(BASE, "src", "*.cpp"))
INC = glob.glob(os.path.join(BASE, "include", "trade", "*.hpp"))
TESTS = glob.glob(os.path.join(BASE, "tests", "*.cpp")) + glob.glob(os.path.join(BASE, "tests", "*.hpp"))

all_files = SRC + INC + TESTS
texts = {p: open(p, encoding="utf-8").read() for p in all_files}

print("=== 1) 匿名命名空间辅助函数 ===")
for path in SRC:
    text = texts[path]
    for block in re.finditer(r"namespace \{(.*?)\n\}  // namespace", text, re.S):
        body = block.group(1)
        for m in re.finditer(r"^\s*(?:[\w:<>,\s\*&]+?)\s+(\w+)\s*\([^;]*?\)\s*\{", body, re.M):
            name = m.group(1)
            if name in ("if", "for", "while", "return"):
                continue
            total = sum(len(re.findall(r"\b" + name + r"\b", t)) for t in texts.values())
            if total <= 1:
                print(f"  未使用: {name}  ({os.path.basename(path)})")

print("\n=== 2) 头文件中的方法被引用次数 ===")
for path in INC:
    text = texts[path]
    for m in re.finditer(r"^\s{2}(?:static\s+)?[\w:<>,\s\*&]+?\s+(\w+)\s*\([^;{]*\)\s*(?:const)?\s*;", text, re.M):
        name = m.group(1)
        total = sum(len(re.findall(r"\b" + name + r"\b", t)) for t in texts.values())
        if total <= 2:   # 声明 + 定义，没有调用
            print(f"  仅声明/定义、无调用: {name:<22} ({os.path.basename(path)}) 出现 {total} 次")

print("\n=== 3) 结构体成员引用次数 ===")
members = ["log", "failure_count_", "reject_reason", "delivery_method", "failed_attempts",
           "must_change_password", "sequence", "size_bytes", "cancel_reason",
           "contact", "confirmed_at", "finish_requested_at", "idempotency_key"]
for name in members:
    total = sum(len(re.findall(r"\b" + name + r"\b", t)) for t in texts.values())
    print(f"  {name:<22} {total:>3} 次")
