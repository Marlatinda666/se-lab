// Copyright 2026 王龙翔. All rights reserved.
// 状态机单元测试：合法转换、终态、非法转换。

#include "tests/harness.hpp"
#include "trade/state_machine.hpp"

using trade::ProductStateMachine;
using trade::ProductStatus;

TEST_CASE(StateMachine_AllowsDesignedTransitions) {
  CHECK(ProductStateMachine::CanTransit(ProductStatus::kDraft,
                                        ProductStatus::kPendingReview));
  CHECK(ProductStateMachine::CanTransit(ProductStatus::kPendingReview,
                                        ProductStatus::kPublished));
  CHECK(ProductStateMachine::CanTransit(ProductStatus::kPublished,
                                        ProductStatus::kReserved));
  CHECK(ProductStateMachine::CanTransit(ProductStatus::kReserved,
                                        ProductStatus::kSold));
  CHECK(ProductStateMachine::CanTransit(ProductStatus::kReserved,
                                        ProductStatus::kPublished));
}

TEST_CASE(StateMachine_RejectsIllegalTransitions) {
  // 已成交是终态，任何转换都不允许。
  CHECK(!ProductStateMachine::CanTransit(ProductStatus::kSold,
                                         ProductStatus::kPublished));
  CHECK(!ProductStateMachine::CanTransit(ProductStatus::kSold,
                                         ProductStatus::kReserved));
  // 草稿不能直接发布，必须经过审核。
  CHECK(!ProductStateMachine::CanTransit(ProductStatus::kDraft,
                                         ProductStatus::kPublished));
  // 已下架不能直接重新发布。
  CHECK(!ProductStateMachine::CanTransit(ProductStatus::kOffline,
                                         ProductStatus::kPublished));
}

TEST_CASE(StateMachine_TerminalAndReviewRules) {
  CHECK(ProductStateMachine::IsTerminal(ProductStatus::kSold));
  CHECK(!ProductStateMachine::IsTerminal(ProductStatus::kPublished));
  CHECK(ProductStateMachine::RequiresReviewToPublish(ProductStatus::kOffline));
  CHECK(ProductStateMachine::RequiresReviewToPublish(
      ProductStatus::kViolationOffline));
  CHECK(!ProductStateMachine::RequiresReviewToPublish(
      ProductStatus::kPublished));
}

TEST_CASE(StateMachine_AllowedTargetsCount) {
  CHECK_EQ(ProductStateMachine::AllowedTargets(ProductStatus::kPublished).size(),
           static_cast<std::size_t>(3));
  CHECK_EQ(ProductStateMachine::AllowedTargets(ProductStatus::kReserved).size(),
           static_cast<std::size_t>(4));
  CHECK_EQ(ProductStateMachine::AllowedTargets(ProductStatus::kSold).size(),
           static_cast<std::size_t>(0));
}
