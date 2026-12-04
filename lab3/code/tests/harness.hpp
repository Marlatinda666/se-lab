// Copyright 2026 王龙翔. All rights reserved.
// 极简测试框架：注册表 + 断言宏，不引入第三方依赖。

#ifndef LAB3_CODE_TESTS_HARNESS_HPP_
#define LAB3_CODE_TESTS_HARNESS_HPP_

#include <functional>
#include <iostream>
#include <sstream>
#include <string>
#include <vector>

namespace testing {

struct Case {
  std::string name;
  std::function<void()> fn;
};

std::vector<Case>& Registry();

struct Registrar {
  Registrar(const std::string& name, std::function<void()> fn);
};

int& CurrentFailures();
std::string& CurrentTest();
void SetCurrentTest(const std::string& name);
void ReportFailure(const char* expr, const char* file, int line,
                   const std::string& detail);

}  // namespace testing

#define TEST_CASE(name)                                        \
  static void name();                                          \
  static ::testing::Registrar registrar_##name(#name, name);   \
  static void name()

#define CHECK(cond)                                                    \
  do {                                                                 \
    if (!(cond)) {                                                     \
      ::testing::ReportFailure(#cond, __FILE__, __LINE__, "");         \
    }                                                                  \
  } while (0)

#define CHECK_MSG(cond, msg)                                           \
  do {                                                                 \
    if (!(cond)) {                                                     \
      ::testing::ReportFailure(#cond, __FILE__, __LINE__, (msg));      \
    }                                                                  \
  } while (0)

#define CHECK_EQ(actual, expected)                                     \
  do {                                                                 \
    const auto& a_ = (actual);                                         \
    const auto& e_ = (expected);                                       \
    if (!(a_ == e_)) {                                                 \
      std::ostringstream os_;                                          \
      os_ << "实际=" << a_ << " 期望=" << e_;                          \
      ::testing::ReportFailure(#actual " == " #expected, __FILE__,     \
                               __LINE__, os_.str());                   \
    }                                                                  \
  } while (0)

#endif  // LAB3_CODE_TESTS_HARNESS_HPP_
