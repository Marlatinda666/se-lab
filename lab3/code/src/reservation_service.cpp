// Copyright 2026 王龙翔. All rights reserved.
// 预约与交易服务：唯一有效预约、幂等、旧版本校验、48 小时自动完成
// （REQ-010 ~ REQ-015、REQ-019、REQ-020）。

#include <sstream>
#include <string>
#include "trade/services.hpp"


namespace trade {

namespace {

bool IsActiveStatus(ReservationStatus status) {
  return status == ReservationStatus::kPending ||
         status == ReservationStatus::kConfirmed;
}

bool IsProductSeller(const Database& db, Id product_id, Id user_id) {
  const Product* product = db.FindProduct(product_id);
  return product != nullptr && product->seller_id == user_id;
}

}  // namespace

Result<Reservation> ReservationService::Create(
    Id buyer_id, Id product_id, const std::string& contact,
    const std::string& delivery_method, int expected_version,
    const std::string& idempotency_key) {
  const User* buyer = db_->FindUser(buyer_id);
  if (buyer == nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kNotFound, "用户不存在");
  }
  if (buyer->role == Role::kAdmin) {
    return Result<Reservation>::Failure(ErrorCode::kForbidden,
                                        "管理员不能发起预约");
  }
  if (contact.empty()) {
    return Result<Reservation>::Failure(ErrorCode::kInvalidArgument,
                                        "联系方式不能为空");
  }
  const Product* product = db_->FindProduct(product_id);
  if (product == nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kNotFound, "商品不存在");
  }
  if (product->seller_id == buyer_id) {
    return Result<Reservation>::Failure(ErrorCode::kForbidden,
                                        "不能预约自己发布的商品");
  }

  // 幂等判断必须放在状态判断之前：重复提交时商品已经变成“已预约”，
  // 若先判状态，就会把正常的重试用“商品不可预约”拒掉（REQ-019）。
  if (!idempotency_key.empty()) {
    const std::int64_t now = clock_->NowSeconds();
    for (const auto& existing : db_->ReservationsByProduct(product_id)) {
      const bool same_key = existing.buyer_id == buyer_id &&
                            existing.idempotency_key == idempotency_key;
      const bool in_window =
          now - existing.created_at <= kIdempotentWindowSeconds;
      if (same_key && in_window) {
        return Result<Reservation>::Success(existing);
      }
    }
  }

  // 唯一有效预约：同一商品同一时刻只允许一条（REQ-010）。
  if (db_->ActiveReservationOf(product_id) != nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kConflict, "商品已被预约");
  }

  if (product->status != ProductStatus::kPublished) {
    return Result<Reservation>::Failure(ErrorCode::kStateViolation,
                                        "商品当前不可预约");
  }
  // 旧页面操作：版本号不一致直接拒绝（REQ-020）。
  if (expected_version != product->version) {
    return Result<Reservation>::Failure(
        ErrorCode::kStaleVersion, "商品状态已变化，请刷新后重试");
  }

  Reservation reservation;
  reservation.id = db_->NextId();
  reservation.product_id = product_id;
  reservation.buyer_id = buyer_id;
  reservation.contact = contact;
  reservation.delivery_method = delivery_method;
  reservation.status = ReservationStatus::kPending;
  reservation.idempotency_key = idempotency_key;
  reservation.created_at = clock_->NowSeconds();
  db_->AddReservation(reservation);

  Status linked = products_->ApplyReservationStatus(
      product_id, ProductStatus::kReserved, "买家预约", buyer_id);
  if (!linked.ok) {
    Reservation* rollback = db_->FindReservation(reservation.id);
    rollback->status = ReservationStatus::kCancelled;
    rollback->cancel_reason = "状态同步失败";
    return Result<Reservation>::Failure(linked.code, linked.message);
  }

  log_->Append(buyer_id, "reservation", reservation.id, "发起预约", "无", "待确认");
  return Result<Reservation>::Success(*db_->FindReservation(reservation.id));
}

Result<Reservation> ReservationService::Cancel(Id operator_id,
                                               Id reservation_id,
                                               const std::string& reason) {
  Reservation* reservation = db_->FindReservation(reservation_id);
  if (reservation == nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kNotFound, "预约不存在");
  }
  const bool is_buyer = reservation->buyer_id == operator_id;
  const bool is_seller = IsProductSeller(*db_, reservation->product_id, operator_id);
  if (!is_buyer && !is_seller) {
    return Result<Reservation>::Failure(ErrorCode::kForbidden,
                                        "只有预约买家或商品卖家可以取消");
  }
  if (reservation->status == ReservationStatus::kCancelled) {
    return Result<Reservation>::Failure(ErrorCode::kConflict, "该预约已取消");
  }
  if (!IsActiveStatus(reservation->status)) {
    return Result<Reservation>::Failure(ErrorCode::kStateViolation,
                                        "当前状态不可取消");
  }

  const std::string from = ToString(reservation->status);
  reservation->status = ReservationStatus::kCancelled;
  reservation->cancel_reason = reason;
  log_->Append(operator_id, "reservation", reservation_id, "取消预约", from,
               "已取消");

  Status linked = products_->ApplyReservationStatus(
      reservation->product_id, ProductStatus::kPublished, "释放商品", operator_id);
  if (!linked.ok) {
    return Result<Reservation>::Failure(linked.code, linked.message);
  }
  return Result<Reservation>::Success(*reservation);
}

Result<Reservation> ReservationService::Confirm(Id operator_id,
                                                Id reservation_id) {
  Reservation* reservation = db_->FindReservation(reservation_id);
  if (reservation == nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kNotFound, "预约不存在");
  }
  if (!IsProductSeller(*db_, reservation->product_id, operator_id)) {
    return Result<Reservation>::Failure(ErrorCode::kForbidden,
                                        "只有卖家可以确认预约");
  }
  if (reservation->status != ReservationStatus::kPending) {
    return Result<Reservation>::Failure(ErrorCode::kStateViolation,
                                        "只有待确认的预约可以确认");
  }
  reservation->status = ReservationStatus::kConfirmed;
  reservation->confirmed_at = clock_->NowSeconds();
  log_->Append(operator_id, "reservation", reservation_id, "卖家确认", "待确认",
               "已确认");
  return Result<Reservation>::Success(*reservation);
}

Result<Reservation> ReservationService::Reject(Id operator_id,
                                               Id reservation_id,
                                               const std::string& reason) {
  Reservation* reservation = db_->FindReservation(reservation_id);
  if (reservation == nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kNotFound, "预约不存在");
  }
  if (!IsProductSeller(*db_, reservation->product_id, operator_id)) {
    return Result<Reservation>::Failure(ErrorCode::kForbidden,
                                        "只有卖家可以拒绝预约");
  }
  if (reason.empty()) {
    return Result<Reservation>::Failure(ErrorCode::kInvalidArgument,
                                        "拒绝必须填写原因");
  }
  if (reservation->status != ReservationStatus::kPending) {
    return Result<Reservation>::Failure(ErrorCode::kStateViolation,
                                        "只有待确认的预约可以拒绝");
  }
  reservation->status = ReservationStatus::kRejected;
  reservation->cancel_reason = reason;
  log_->Append(operator_id, "reservation", reservation_id, "卖家拒绝", "待确认",
               "已拒绝");

  Status linked = products_->ApplyReservationStatus(
      reservation->product_id, ProductStatus::kPublished, "释放商品", operator_id);
  if (!linked.ok) {
    return Result<Reservation>::Failure(linked.code, linked.message);
  }
  return Result<Reservation>::Success(*reservation);
}

Result<Reservation> ReservationService::Complete(Id operator_id,
                                                 Id reservation_id) {
  Reservation* reservation = db_->FindReservation(reservation_id);
  if (reservation == nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kNotFound, "预约不存在");
  }
  if (reservation->buyer_id != operator_id) {
    return Result<Reservation>::Failure(ErrorCode::kForbidden,
                                        "只有买家可以确认完成");
  }
  if (reservation->status != ReservationStatus::kConfirmed) {
    return Result<Reservation>::Failure(ErrorCode::kStateViolation,
                                        "只有已确认的预约可以完成");
  }
  reservation->status = ReservationStatus::kCompleted;
  reservation->finish_requested_at = 0;
  log_->Append(operator_id, "reservation", reservation_id, "买家确认完成",
               "已确认", "已完成");

  Status linked = products_->ApplyReservationStatus(
      reservation->product_id, ProductStatus::kSold, "成交", operator_id);
  if (!linked.ok) {
    return Result<Reservation>::Failure(linked.code, linked.message);
  }
  return Result<Reservation>::Success(*reservation);
}

Result<Reservation> ReservationService::RequestComplete(Id operator_id,
                                                        Id reservation_id) {
  Reservation* reservation = db_->FindReservation(reservation_id);
  if (reservation == nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kNotFound, "预约不存在");
  }
  if (!IsProductSeller(*db_, reservation->product_id, operator_id)) {
    return Result<Reservation>::Failure(ErrorCode::kForbidden,
                                        "只有卖家可以请求完成");
  }
  if (reservation->status != ReservationStatus::kConfirmed) {
    return Result<Reservation>::Failure(ErrorCode::kStateViolation,
                                        "只有已确认的预约可以请求完成");
  }
  if (reservation->finish_requested_at != 0) {
    return Result<Reservation>::Failure(ErrorCode::kConflict,
                                        "已发起过请求，等待买家确认");
  }
  reservation->finish_requested_at = clock_->NowSeconds();
  log_->Append(operator_id, "reservation", reservation_id, "卖家请求完成",
               "已确认", "已确认");
  return Result<Reservation>::Success(*reservation);
}

Result<Reservation> ReservationService::WithdrawCompleteRequest(
    Id operator_id, Id reservation_id) {
  Reservation* reservation = db_->FindReservation(reservation_id);
  if (reservation == nullptr) {
    return Result<Reservation>::Failure(ErrorCode::kNotFound, "预约不存在");
  }
  if (reservation->buyer_id != operator_id) {
    return Result<Reservation>::Failure(ErrorCode::kForbidden,
                                        "只有买家可以撤回");
  }
  if (reservation->finish_requested_at == 0) {
    return Result<Reservation>::Failure(ErrorCode::kConflict,
                                        "当前没有进行中的完成请求");
  }
  reservation->finish_requested_at = 0;
  log_->Append(operator_id, "reservation", reservation_id, "买家撤回", "已确认",
               "已确认");
  return Result<Reservation>::Success(*reservation);
}

int ReservationService::AutoCompleteTick() {
  const std::int64_t now = clock_->NowSeconds();
  int completed = 0;
  for (const auto& snapshot : db_->AllReservations()) {
    if (snapshot.status != ReservationStatus::kConfirmed) {
      continue;
    }
    if (snapshot.finish_requested_at == 0) {
      continue;
    }
    if (now - snapshot.finish_requested_at < kAutoCompleteSeconds) {
      continue;
    }
    Reservation* reservation = db_->FindReservation(snapshot.id);
    reservation->status = ReservationStatus::kCompleted;
    reservation->finish_requested_at = 0;
    log_->Append(0, "reservation", reservation->id, "超时自动完成", "已确认",
                 "已完成");
    Status linked = products_->ApplyReservationStatus(
        reservation->product_id, ProductStatus::kSold, "自动成交", 0);
    if (linked.ok) {
      ++completed;
    }
  }
  return completed;
}

const Reservation* ReservationService::Get(Id reservation_id) const {
  return db_->FindReservation(reservation_id);
}

}  // namespace trade
