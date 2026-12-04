// Copyright 2026 王龙翔. All rights reserved.
// 枚举转字符串与内存数据库实现。

#include "trade/core.hpp"
#include <string>
#include <vector>
#include "trade/model.hpp"

namespace trade {

const char* ToString(Role value) {
  switch (value) {
    case Role::kBuyer:
      return "买家";
    case Role::kSeller:
      return "卖家";
    case Role::kAdmin:
      return "管理员";
  }
  return "未知";
}

const char* ToString(ProductStatus value) {
  switch (value) {
    case ProductStatus::kDraft:
      return "草稿";
    case ProductStatus::kPendingReview:
      return "待审核";
    case ProductStatus::kRejected:
      return "已驳回";
    case ProductStatus::kPublished:
      return "已发布";
    case ProductStatus::kReserved:
      return "已预约";
    case ProductStatus::kSold:
      return "已成交";
    case ProductStatus::kOffline:
      return "已下架";
    case ProductStatus::kViolationOffline:
      return "违规下架";
  }
  return "未知";
}

const char* ToString(ReservationStatus value) {
  switch (value) {
    case ReservationStatus::kPending:
      return "待确认";
    case ReservationStatus::kConfirmed:
      return "已确认";
    case ReservationStatus::kCancelled:
      return "已取消";
    case ReservationStatus::kRejected:
      return "已拒绝";
    case ReservationStatus::kCompleted:
      return "已完成";
  }
  return "未知";
}

const char* ToString(AuditResult value) {
  switch (value) {
    case AuditResult::kApproved:
      return "通过";
    case AuditResult::kRejected:
      return "驳回";
  }
  return "未知";
}

const char* ToString(ErrorCode value) {
  switch (value) {
    case ErrorCode::kOk:
      return "OK";
    case ErrorCode::kInvalidArgument:
      return "INVALID_ARGUMENT";
    case ErrorCode::kUnauthorized:
      return "UNAUTHORIZED";
    case ErrorCode::kForbidden:
      return "FORBIDDEN";
    case ErrorCode::kNotFound:
      return "NOT_FOUND";
    case ErrorCode::kConflict:
      return "CONFLICT";
    case ErrorCode::kStaleVersion:
      return "STALE_VERSION";
    case ErrorCode::kStateViolation:
      return "STATE_VIOLATION";
  }
  return "UNKNOWN";
}

Id Database::NextId() { return next_id_++; }

User* Database::FindUser(Id id) {
  auto it = users_.find(id);
  return it == users_.end() ? nullptr : &it->second;
}

const User* Database::FindUser(Id id) const {
  auto it = users_.find(id);
  return it == users_.end() ? nullptr : &it->second;
}

User* Database::FindUserByAccount(const std::string& account) {
  for (auto& entry : users_) {
    if (entry.second.phone == account || entry.second.email == account) {
      return &entry.second;
    }
  }
  return nullptr;
}

bool Database::AddUser(const User& user) {
  if (users_.count(user.id) != 0) {
    return false;
  }
  users_.emplace(user.id, user);
  return true;
}

std::vector<User> Database::AllUsers() const {
  std::vector<User> out;
  out.reserve(users_.size());
  for (const auto& entry : users_) {
    out.push_back(entry.second);
  }
  return out;
}

Product* Database::FindProduct(Id id) {
  auto it = products_.find(id);
  return it == products_.end() ? nullptr : &it->second;
}

const Product* Database::FindProduct(Id id) const {
  auto it = products_.find(id);
  return it == products_.end() ? nullptr : &it->second;
}

bool Database::AddProduct(const Product& product) {
  if (products_.count(product.id) != 0) {
    return false;
  }
  products_.emplace(product.id, product);
  return true;
}

std::vector<Product> Database::AllProducts() const {
  std::vector<Product> out;
  out.reserve(products_.size());
  for (const auto& entry : products_) {
    out.push_back(entry.second);
  }
  return out;
}

std::vector<Product> Database::ProductsBySeller(Id seller_id) const {
  std::vector<Product> out;
  for (const auto& entry : products_) {
    if (entry.second.seller_id == seller_id) {
      out.push_back(entry.second);
    }
  }
  return out;
}

Reservation* Database::FindReservation(Id id) {
  auto it = reservations_.find(id);
  return it == reservations_.end() ? nullptr : &it->second;
}

const Reservation* Database::FindReservation(Id id) const {
  auto it = reservations_.find(id);
  return it == reservations_.end() ? nullptr : &it->second;
}

bool Database::AddReservation(const Reservation& reservation) {
  if (reservations_.count(reservation.id) != 0) {
    return false;
  }
  reservations_.emplace(reservation.id, reservation);
  return true;
}

std::vector<Reservation> Database::ReservationsByProduct(Id product_id) const {
  std::vector<Reservation> out;
  for (const auto& entry : reservations_) {
    if (entry.second.product_id == product_id) {
      out.push_back(entry.second);
    }
  }
  return out;
}

std::vector<Reservation> Database::AllReservations() const {
  std::vector<Reservation> out;
  out.reserve(reservations_.size());
  for (const auto& entry : reservations_) {
    out.push_back(entry.second);
  }
  return out;
}

const Reservation* Database::ActiveReservationOf(Id product_id) const {
  for (const auto& entry : reservations_) {
    if (entry.second.product_id == product_id && entry.second.IsActive()) {
      return &entry.second;
    }
  }
  return nullptr;
}

void Database::AddAuditRecord(const AuditRecord& record) {
  audits_.push_back(record);
}

std::vector<AuditRecord> Database::AuditsOf(Id product_id) const {
  std::vector<AuditRecord> out;
  for (const auto& record : audits_) {
    if (record.product_id == product_id) {
      out.push_back(record);
    }
  }
  return out;
}

void Database::AddLog(const OperationLog& log) { logs_.push_back(log); }

std::vector<OperationLog> Database::AllLogs() const { return logs_; }

}  // namespace trade
