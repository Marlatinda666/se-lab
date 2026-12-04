// Copyright 2026 王龙翔. All rights reserved.
// 商品管理单元测试（REQ-003 ~ REQ-008、REQ-024、REQ-020）。

#include <string>
#include "tests/fixture.hpp"

using trade::ErrorCode;
using trade::ProductStatus;

TEST_CASE(Product_DraftToPublished) {
  Fixture f;
  auto draft = f.products.CreateDraft(f.seller_id, "鼠标", "九成新", 39900, "数码外设");
  CHECK(draft.ok);
  CHECK(draft.value.status == ProductStatus::kDraft);

  // 缺图片时提交应被拒。
  auto early = f.products.SubmitForReview(f.seller_id, draft.value.id);
  CHECK(!early.ok);
  CHECK(early.code == ErrorCode::kInvalidArgument);

  CHECK(f.products.AddImage(f.seller_id, draft.value.id, "a.jpg", 100000, "jpg").ok);
  CHECK(f.products.SubmitForReview(f.seller_id, draft.value.id).ok);
  CHECK(f.products.Get(draft.value.id)->status == ProductStatus::kPendingReview);

  auto approved = f.products.Approve(f.admin_id, draft.value.id);
  CHECK(approved.ok);
  CHECK(f.products.Get(draft.value.id)->status == ProductStatus::kPublished);
  CHECK_EQ(f.ctx.db.AuditsOf(draft.value.id).size(), static_cast<std::size_t>(1));
}

TEST_CASE(Product_RejectRequiresReasonAndKeepsHistory) {
  Fixture f;
  auto draft = f.products.CreateDraft(f.seller_id, "书", "旧书", 4500, "教材书籍");
  f.products.AddImage(f.seller_id, draft.value.id, "b.jpg", 100000, "jpg");
  f.products.SubmitForReview(f.seller_id, draft.value.id);

  auto no_reason = f.products.Reject(f.admin_id, draft.value.id, "");
  CHECK(!no_reason.ok);

  auto rejected = f.products.Reject(f.admin_id, draft.value.id, "图片模糊");
  CHECK(rejected.ok);
  CHECK(f.products.Get(draft.value.id)->status == ProductStatus::kRejected);

  // 修改后重新提交，历史审核记录保留。
  f.products.SubmitForReview(f.seller_id, draft.value.id);
  f.products.Approve(f.admin_id, draft.value.id);
  CHECK_EQ(f.ctx.db.AuditsOf(draft.value.id).size(), static_cast<std::size_t>(2));
}

TEST_CASE(Product_OnlyOneAdminCanApprove) {
  Fixture f;
  auto draft = f.products.CreateDraft(f.seller_id, "台灯", "可用", 3000, "生活电器");
  f.products.AddImage(f.seller_id, draft.value.id, "c.jpg", 100000, "jpg");
  f.products.SubmitForReview(f.seller_id, draft.value.id);

  CHECK(f.products.Approve(f.admin_id, draft.value.id).ok);
  auto second = f.products.Approve(f.admin_id, draft.value.id);
  CHECK(!second.ok);
  CHECK(second.code == ErrorCode::kConflict);
}

TEST_CASE(Product_NonAdminCannotAudit) {
  Fixture f;
  auto draft = f.products.CreateDraft(f.seller_id, "椅子", "折叠", 3500, "家具");
  f.products.AddImage(f.seller_id, draft.value.id, "d.jpg", 100000, "jpg");
  f.products.SubmitForReview(f.seller_id, draft.value.id);

  auto by_buyer = f.products.Approve(f.buyer_id, draft.value.id);
  CHECK(!by_buyer.ok);
  CHECK(by_buyer.code == ErrorCode::kForbidden);
}

TEST_CASE(Product_ModifyRejectsStaleVersion) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("显示器", 48000, "数码外设");
  const int version = f.products.Get(pid)->version;

  auto stale = f.products.Modify(f.seller_id, pid, "显示器（降价）", "", 46000,
                                 version - 1);
  CHECK(!stale.ok);
  CHECK(stale.code == ErrorCode::kStaleVersion);

  auto ok = f.products.Modify(f.seller_id, pid, "显示器（降价）", "", 46000, version);
  CHECK(ok.ok);
  CHECK(ok.value.version == version + 1);
}

TEST_CASE(Product_ImageRules) {
  Fixture f;
  auto draft = f.products.CreateDraft(f.seller_id, "键盘", "机械", 20000, "数码外设");

  auto bad_format = f.products.AddImage(f.seller_id, draft.value.id, "x.gif", 1000, "gif");
  CHECK(!bad_format.ok);

  auto too_large =
      f.products.AddImage(f.seller_id, draft.value.id, "x.jpg", 6LL * 1024 * 1024, "jpg");
  CHECK(!too_large.ok);

  for (int i = 0; i < 9; ++i) {
    CHECK(f.products.AddImage(f.seller_id, draft.value.id, "p.jpg", 1000, "jpg").ok);
  }
  auto tenth = f.products.AddImage(f.seller_id, draft.value.id, "p.jpg", 1000, "jpg");
  CHECK(!tenth.ok);
  CHECK(tenth.code == ErrorCode::kConflict);
}

TEST_CASE(Product_OfflineBlockedWhileReserved) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("耳机", 12000, "数码配件");
  const int version = f.products.Get(pid)->version;
  CHECK(f.reservations.Create(f.buyer_id, pid, "138****0000", "自提", version, "k1").ok);

  auto blocked = f.products.TakeOffline(f.seller_id, pid, "不想卖了");
  CHECK(!blocked.ok);
  CHECK(blocked.code == ErrorCode::kStateViolation);

  auto active = f.ctx.db.ActiveReservationOf(pid);
  CHECK(active != nullptr);
  f.reservations.Cancel(f.buyer_id, active->id, "买家改主意");

  auto offline = f.products.TakeOffline(f.seller_id, pid, "不想卖了");
  CHECK(offline.ok);
  CHECK(f.products.Get(pid)->status == ProductStatus::kOffline);
}

TEST_CASE(Product_ViolationOfflineCancelsReservation) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("违规商品", 9900, "其他");
  const int version = f.products.Get(pid)->version;
  auto created = f.reservations.Create(f.buyer_id, pid, "138****0000", "自提", version, "k2");
  CHECK(created.ok);

  auto violation = f.products.ViolationOffline(f.admin_id, pid, "疑似违禁品");
  CHECK(violation.ok);
  CHECK(f.products.Get(pid)->status == ProductStatus::kViolationOffline);

  const auto* reservation = f.reservations.Get(created.value.id);
  CHECK(reservation->status == trade::ReservationStatus::kCancelled);
  CHECK_EQ(reservation->cancel_reason, std::string("商品违规下架"));

  // 卖家不能自己恢复。
  auto restore = f.products.SubmitForReview(f.seller_id, pid);
  CHECK(restore.ok);  // 违规下架仍可提交审核，但必须经管理员复核
  CHECK(f.products.Get(pid)->status == ProductStatus::kPendingReview);
}
