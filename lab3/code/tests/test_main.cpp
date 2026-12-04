// Copyright 2026 王龙翔. All rights reserved.
// 测试运行器：串行执行全部注册用例并汇总结果。

#include <iostream>
#include <string>
#include <utility>
#include <vector>
#include "tests/harness.hpp"


namespace testing {

std::vector<Case>& Registry() {
  static std::vector<Case> registry;
  return registry;
}

Registrar::Registrar(const std::string& name, std::function<void()> fn) {
  Registry().push_back(Case{name, std::move(fn)});
}

int& CurrentFailures() {
  static int failures = 0;
  return failures;
}

std::string& CurrentTest() {
  static std::string current;
  return current;
}

void SetCurrentTest(const std::string& name) { CurrentTest() = name; }

void ReportFailure(const char* expr, const char* file, int line,
                   const std::string& detail) {
  ++CurrentFailures();
  std::cout << "    [FAIL] " << expr << "\n"
            << "           位于 " << file << ":" << line;
  if (!detail.empty()) {
    std::cout << "  " << detail;
  }
  std::cout << "\n";
}

}  // namespace testing

int main() {
  int failed_cases = 0;
  const auto& cases = testing::Registry();
  std::cout << "运行 " << cases.size() << " 个测试用例\n\n";

  for (const auto& item : cases) {
    testing::SetCurrentTest(item.name);
    const int before = testing::CurrentFailures();
    std::cout << "[ RUN  ] " << item.name << "\n";
    item.fn();
    const int delta = testing::CurrentFailures() - before;
    if (delta == 0) {
      std::cout << "[  OK  ] " << item.name << "\n";
    } else {
      ++failed_cases;
      std::cout << "[ FAIL ] " << item.name << "（" << delta << " 处断言失败）\n";
    }
  }

  std::cout << "\n共 " << cases.size() << " 个用例，失败 " << failed_cases << " 个\n";
  return failed_cases == 0 ? 0 : 1;
}
