# -*- coding: utf-8 -*-
"""按 cpplint 报告自动修整：头文件保护宏、长整型、缺失 include、include 路径。"""
import glob
import io
import os
import re

BASE = r"D:\软件工程\lab1\lab3\code"

GUARDS = {
    "include/trade/core.hpp": "LAB3_CODE_INCLUDE_TRADE_CORE_HPP_",
    "include/trade/model.hpp": "LAB3_CODE_INCLUDE_TRADE_MODEL_HPP_",
    "include/trade/services.hpp": "LAB3_CODE_INCLUDE_TRADE_SERVICES_HPP_",
    "include/trade/state_machine.hpp": "LAB3_CODE_INCLUDE_TRADE_STATE_MACHINE_HPP_",
    "tests/harness.hpp": "LAB3_CODE_TESTS_HARNESS_HPP_",
    "tests/fixture.hpp": "LAB3_CODE_TESTS_FIXTURE_HPP_",
}

changed = []

for rel, guard in GUARDS.items():
    path = os.path.join(BASE, rel.replace("/", os.sep))
    src = io.open(path, encoding="utf-8").read()
    original = src
    # 替换 #ifndef / #define 上的旧宏，以及 #endif 注释
    src = re.sub(r"#ifndef\s+\w+_HPP_", "#ifndef " + guard, src, count=1)
    src = re.sub(r"#define\s+\w+_HPP_", "#define " + guard, src, count=1)
    src = re.sub(r"#endif\s+//\s*\w+_HPP_", "#endif  // " + guard, src)
    if src != original:
        io.open(path, "w", encoding="utf-8", newline="\n").write(src)
        changed.append(rel)

# long long -> std::int64_t
for pattern in ("src/*.cpp", "include/trade/*.hpp", "tests/*.cpp", "tests/*.hpp"):
    for path in glob.glob(os.path.join(BASE, pattern.replace("/", os.sep))):
        src = io.open(path, encoding="utf-8").read()
        original = src
        src = re.sub(r"\blong long\b", "std::int64_t", src)
        if src != original:
            io.open(path, "w", encoding="utf-8", newline="\n").write(src)
            changed.append(os.path.relpath(path, BASE))

# 测试头文件改为带目录的 include
for path in glob.glob(os.path.join(BASE, "tests", "*.cpp")):
    src = io.open(path, encoding="utf-8").read()
    original = src
    src = src.replace('#include "harness.hpp"', '#include "tests/harness.hpp"')
    src = src.replace('#include "fixture.hpp"', '#include "tests/fixture.hpp"')
    if src != original:
        io.open(path, "w", encoding="utf-8", newline="\n").write(src)
        changed.append(os.path.relpath(path, BASE))

# 头文件里用到 std::move / std::int64_t，补 <utility> 与 <cstdint>
for path in glob.glob(os.path.join(BASE, "include", "trade", "*.hpp")):
    src = io.open(path, encoding="utf-8").read()
    original = src
    if "std::move" in src and "#include <utility>" not in src:
        src = src.replace("#include <vector>", "#include <utility>\n#include <vector>", 1)
    if "std::int64_t" in src and "#include <cstdint>" not in src:
        src = src.replace("#include <string>", "#include <cstdint>\n#include <string>", 1)
    if src != original:
        io.open(path, "w", encoding="utf-8", newline="\n").write(src)
        changed.append(os.path.relpath(path, BASE))

print("修改文件数:", len(set(changed)))
for name in sorted(set(changed)):
    print("  ", name)
