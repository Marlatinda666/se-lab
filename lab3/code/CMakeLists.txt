cmake_minimum_required(VERSION 3.16)
project(campus_trade LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

if(MSVC)
  add_compile_options(/W4 /WX- /utf-8)
endif()

add_library(trade_core
  src/core.cpp
  src/state_machine.cpp
  src/log_service.cpp
  src/user_service.cpp
  src/product_service.cpp
  src/reservation_service.cpp
  src/query_service.cpp
)

target_include_directories(trade_core PUBLIC ${CMAKE_CURRENT_SOURCE_DIR}/include)

add_executable(trade_cli src/main.cpp)
target_link_libraries(trade_cli PRIVATE trade_core)

enable_testing()
add_executable(trade_tests
  tests/test_main.cpp
  tests/test_state_machine.cpp
  tests/test_user.cpp
  tests/test_product.cpp
  tests/test_reservation.cpp
)
target_link_libraries(trade_tests PRIVATE trade_core)
# 测试头文件按 "tests/xxx.hpp" 引用（cpplint 的 include_subdir 要求）
target_include_directories(trade_tests PRIVATE ${CMAKE_CURRENT_SOURCE_DIR})
add_test(NAME unit_tests COMMAND trade_tests)
