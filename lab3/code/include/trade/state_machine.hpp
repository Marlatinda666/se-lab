// Copyright 2026 王龙翔. All rights reserved.
// 商品状态机：八状态与合法转换，直接对应实验二状态图。

#ifndef LAB3_CODE_INCLUDE_TRADE_STATE_MACHINE_HPP_
#define LAB3_CODE_INCLUDE_TRADE_STATE_MACHINE_HPP_

#include <string>
#include <vector>

#include "trade/core.hpp"

namespace trade {

class ProductStateMachine {
 public:
  // 判断 from -> to 是否为合法转换。
  static bool CanTransit(ProductStatus from, ProductStatus to);

  // 列出某状态的全部合法后继。
  static std::vector<ProductStatus> AllowedTargets(ProductStatus from);

  // 终态：不再接受任何转换。
  static bool IsTerminal(ProductStatus status);

  // 是否需要重新走审核才能再次公开。
  static bool RequiresReviewToPublish(ProductStatus status);

  // 供报告引用的转换表文本。
  static std::string DescribeTable();
};

}  // namespace trade

#endif  // LAB3_CODE_INCLUDE_TRADE_STATE_MACHINE_HPP_
