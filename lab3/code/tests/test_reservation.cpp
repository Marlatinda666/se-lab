// Copyright 2026 王龙翔. All rights reserved.
// 预约与交易单元测试（REQ-010 ~ REQ-015、REQ-019、REQ-020）。

#include <string>

#include "tests/fixture.hpp"

using trade::ErrorCode;
using trade::ProductStatus;
using trade::ReservationStatus;

TEST_CASE(Reservation_OnlyOneActivePerProduct) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("自行车", 65000, "交通工具");
  const int version = f.products.Get(pid)->version;

  auto first = f.reservations.Create(f.buyer_id, pid, "138****0000", "校门口", version, "a");
  CHECK(first.ok);
  CHECK(f.products.Get(pid)->status == ProductStatus::kReserved);

  auto other = f.users.Register("buyer2@nju.edu.cn", "pass1234", "另一个人",
                                trade::Role::kBuyer);
  auto second = f.reservations.Create(other.value.id, pid, "139****1111", "校门口",
                                      version + 1, "b");
  CHECK(!second.ok);
  CHECK(second.code == ErrorCode::kConflict);
  CHECK_EQ(f.ctx.db.ReservationsByProduct(pid).size(), static_cast<std::size_t>(1));
}

TEST_CASE(Reservation_IdempotentWithinWindow) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("台灯", 3000, "生活电器");
  const int version = f.products.Get(pid)->version;

  auto r1 = f.reservations.Create(f.buyer_id, pid, "138", "自提", version, "same-key");
  CHECK(r1.ok);
  auto r2 = f.reservations.Create(f.buyer_id, pid, "138", "自提", version, "same-key");
  CHECK(r2.ok);
  CHECK_EQ(r1.value.id, r2.value.id);
  CHECK_EQ(f.ctx.db.ReservationsByProduct(pid).size(), static_cast<std::size_t>(1));

  // 超出 24 小时窗口后，同一 key 视为新请求。
  f.clock.Advance(trade::kIdempotentWindowSeconds + 1);
  // 此时商品已是已预约，仍应被唯一性拦住。
  auto r3 = f.reservations.Create(f.buyer_id, pid, "138", "自提", version, "same-key");
  CHECK(!r3.ok);
}

TEST_CASE(Reservation_StaleVersionRejected) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("键盘", 20000, "数码外设");
  const int version = f.products.Get(pid)->version;

  auto stale = f.reservations.Create(f.buyer_id, pid, "138", "自提", version - 1, "k");
  CHECK(!stale.ok);
  CHECK(stale.code == ErrorCode::kStaleVersion);
}

TEST_CASE(Reservation_CannotReserveOwnProduct) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("自己发布", 1000, "其他");
  const int version = f.products.Get(pid)->version;

  auto own = f.reservations.Create(f.seller_id, pid, "138", "自提", version, "k");
  CHECK(!own.ok);
  CHECK(own.code == ErrorCode::kForbidden);
}

TEST_CASE(Reservation_ConfirmThenComplete) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("洗衣机", 26000, "生活电器");
  const int version = f.products.Get(pid)->version;
  auto created = f.reservations.Create(f.buyer_id, pid, "138", "宿舍楼下", version, "k");
  CHECK(created.ok);

  // 买家不能替卖家确认。
  auto by_buyer = f.reservations.Confirm(f.buyer_id, created.value.id);
  CHECK(!by_buyer.ok);

  auto confirmed = f.reservations.Confirm(f.seller_id, created.value.id);
  CHECK(confirmed.ok);
  CHECK(confirmed.value.status == ReservationStatus::kConfirmed);

  auto completed = f.reservations.Complete(f.buyer_id, created.value.id);
  CHECK(completed.ok);
  CHECK(f.products.Get(pid)->status == ProductStatus::kSold);
  CHECK(f.products.Get(pid)->status != ProductStatus::kPublished);
}

TEST_CASE(Reservation_CancelReturnsProductToPublished) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("书", 4500, "教材书籍");
  const int version = f.products.Get(pid)->version;
  auto created = f.reservations.Create(f.buyer_id, pid, "138", "自提", version, "k");
  CHECK(created.ok);
  CHECK(f.products.Get(pid)->status == ProductStatus::kReserved);

  auto cancelled = f.reservations.Cancel(f.buyer_id, created.value.id, "不想要了");
  CHECK(cancelled.ok);
  CHECK(f.products.Get(pid)->status == ProductStatus::kPublished);

  // 取消后商品可被再次预约。
  auto again = f.reservations.Create(f.buyer_id, pid, "138", "自提",
                                     f.products.Get(pid)->version, "k2");
  CHECK(again.ok);
}

TEST_CASE(Reservation_DoubleCancelIsRejected) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("灯", 2000, "其他");
  const int version = f.products.Get(pid)->version;
  auto created = f.reservations.Create(f.buyer_id, pid, "138", "自提", version, "k");
  CHECK(f.reservations.Cancel(f.buyer_id, created.value.id, "第一次").ok);
  auto second = f.reservations.Cancel(f.buyer_id, created.value.id, "第二次");
  CHECK(!second.ok);
  CHECK(second.code == ErrorCode::kConflict);
}

TEST_CASE(Reservation_AutoCompleteAfter48Hours) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("投影仪", 88000, "数码外设");
  const int version = f.products.Get(pid)->version;
  auto created = f.reservations.Create(f.buyer_id, pid, "138", "自提", version, "k");
  CHECK(created.ok);
  CHECK(f.reservations.Confirm(f.seller_id, created.value.id).ok);
  CHECK(f.reservations.RequestComplete(f.seller_id, created.value.id).ok);

  // 47 小时：不应自动完成。
  f.clock.Advance(47 * 3600);
  CHECK_EQ(f.reservations.AutoCompleteTick(), 0);
  CHECK(f.reservations.Get(created.value.id)->status == ReservationStatus::kConfirmed);

  // 再推进 2 小时：应自动完成。
  f.clock.Advance(2 * 3600);
  CHECK_EQ(f.reservations.AutoCompleteTick(), 1);
  CHECK(f.reservations.Get(created.value.id)->status == ReservationStatus::kCompleted);
  CHECK(f.products.Get(pid)->status == ProductStatus::kSold);
}

TEST_CASE(Reservation_BuyerCanWithdrawAutoComplete) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("相机", 210000, "数码外设");
  const int version = f.products.Get(pid)->version;
  auto created = f.reservations.Create(f.buyer_id, pid, "138", "自提", version, "k");
  CHECK(f.reservations.Confirm(f.seller_id, created.value.id).ok);
  CHECK(f.reservations.RequestComplete(f.seller_id, created.value.id).ok);

  f.clock.Advance(10 * 3600);
  auto withdrawn = f.reservations.WithdrawCompleteRequest(f.buyer_id, created.value.id);
  CHECK(withdrawn.ok);

  f.clock.Advance(60 * 3600);
  CHECK_EQ(f.reservations.AutoCompleteTick(), 0);
  CHECK(f.reservations.Get(created.value.id)->status == ReservationStatus::kConfirmed);
}

TEST_CASE(Reservation_RequestCompleteTwiceRejected) {
  Fixture f;
  const trade::Id pid = f.MakePublishedProduct("桌子", 3500, "家具");
  const int version = f.products.Get(pid)->version;
  auto created = f.reservations.Create(f.buyer_id, pid, "138", "自提", version, "k");
  CHECK(f.reservations.Confirm(f.seller_id, created.value.id).ok);
  CHECK(f.reservations.RequestComplete(f.seller_id, created.value.id).ok);
  auto again = f.reservations.RequestComplete(f.seller_id, created.value.id);
  CHECK(!again.ok);
  CHECK(again.code == ErrorCode::kConflict);
}
