// Copyright 2026 王龙翔. All rights reserved.
// 商品状态机实现。转换关系直接来自实验二状态图，不从代码里“猜”。

#include "trade/state_machine.hpp"

#include <sstream>
#include <string>
#include <vector>

namespace trade {

namespace {

struct Transition {
  ProductStatus from;
  ProductStatus to;
};

// 全部合法转换，集中在此表。新增状态时只改这张表，
// 不在业务代码里散落 if/switch。
constexpr Transition kTransitions[] = {
    {ProductStatus::kDraft, ProductStatus::kPendingReview},
    {ProductStatus::kPendingReview, ProductStatus::kPublished},
    {ProductStatus::kPendingReview, ProductStatus::kRejected},
    {ProductStatus::kRejected, ProductStatus::kPendingReview},
    {ProductStatus::kPublished, ProductStatus::kReserved},
    {ProductStatus::kPublished, ProductStatus::kOffline},
    {ProductStatus::kPublished, ProductStatus::kViolationOffline},
    {ProductStatus::kReserved, ProductStatus::kPublished},
    {ProductStatus::kReserved, ProductStatus::kSold},
    {ProductStatus::kReserved, ProductStatus::kOffline},
    {ProductStatus::kReserved, ProductStatus::kViolationOffline},
    {ProductStatus::kOffline, ProductStatus::kPendingReview},
    {ProductStatus::kViolationOffline, ProductStatus::kPendingReview},
    {ProductStatus::kViolationOffline, ProductStatus::kOffline},
};

}  // namespace

bool ProductStateMachine::CanTransit(ProductStatus from, ProductStatus to) {
  for (const auto& t : kTransitions) {
    if (t.from == from && t.to == to) {
      return true;
    }
  }
  return false;
}

std::vector<ProductStatus> ProductStateMachine::AllowedTargets(
    ProductStatus from) {
  std::vector<ProductStatus> out;
  for (const auto& t : kTransitions) {
    if (t.from == from) {
      out.push_back(t.to);
    }
  }
  return out;
}

bool ProductStateMachine::IsTerminal(ProductStatus status) {
  return AllowedTargets(status).empty();
}

bool ProductStateMachine::RequiresReviewToPublish(ProductStatus status) {
  return status == ProductStatus::kOffline ||
         status == ProductStatus::kViolationOffline;
}

std::string ProductStateMachine::DescribeTable() {
  std::ostringstream os;
  const ProductStatus all[] = {
      ProductStatus::kDraft,       ProductStatus::kPendingReview,
      ProductStatus::kRejected,    ProductStatus::kPublished,
      ProductStatus::kReserved,    ProductStatus::kSold,
      ProductStatus::kOffline,     ProductStatus::kViolationOffline,
  };
  for (auto from : all) {
    os << ToString(from) << " -> ";
    auto targets = AllowedTargets(from);
    if (targets.empty()) {
      os << "（终态）";
    } else {
      for (std::size_t i = 0; i < targets.size(); ++i) {
        if (i != 0) {
          os << " / ";
        }
        os << ToString(targets[i]);
      }
    }
    os << "\n";
  }
  return os.str();
}

}  // namespace trade
