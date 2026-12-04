// Copyright 2026 王龙翔. All rights reserved.
// 领域实体与内存数据库。实体字段直接对应实验二类图。

#ifndef LAB3_CODE_INCLUDE_TRADE_MODEL_HPP_
#define LAB3_CODE_INCLUDE_TRADE_MODEL_HPP_

#include <algorithm>
#include <cstdint>
#include <map>
#include <memory>
#include <string>
#include <unordered_map>
#include <vector>

#include "trade/core.hpp"

namespace trade {

// 单个商品最多 9 张图片，单张不超过 5MB，仅 jpg/png（REQ-024）。
constexpr int kMaxImagesPerProduct = 9;
constexpr std::int64_t kMaxImageBytes = 5LL * 1024 * 1024;

// 预约幂等窗口：同一买家对同一商品 24 小时内重复提交视为同一请求（REQ-019）。
constexpr std::int64_t kIdempotentWindowSeconds = 24 * 3600;

// 自动完成等待期：卖家请求完成后 48 小时无异议则自动成交（REQ-013）。
constexpr std::int64_t kAutoCompleteSeconds = 48 * 3600;

struct User {
  Id id{0};
  std::string phone;
  std::string email;
  std::string password_hash;
  std::string nickname;
  Role role{Role::kBuyer};
  bool locked{false};
  bool must_change_password{false};
  int failed_attempts{0};
  std::int64_t created_at{0};

  // 用于唯一性校验（REQ-001）：手机号与邮箱各占一个唯一键。
  std::string UniqueKey() const {
    return phone.empty() ? email : phone;
  }
};

struct ProductImage {
  Id id{0};
  Id product_id{0};
  int sequence{0};
  std::string url;
  std::int64_t size_bytes{0};
  std::string format;  // "jpg" 或 "png"
};

struct Product {
  Id id{0};
  Id seller_id{0};
  std::string title;
  std::string description;
  std::int64_t price_cents{0};  // 以分存储，避免浮点误差
  std::string category;
  ProductStatus status{ProductStatus::kDraft};
  int version{1};  // 乐观锁版本号（REQ-020）
  std::int64_t created_at{0};
  std::int64_t updated_at{0};
  std::string reject_reason;
  std::vector<ProductImage> images;

  bool IsPubliclyVisible() const {
    return status == ProductStatus::kPublished ||
           status == ProductStatus::kReserved;
  }
};

struct AuditRecord {
  Id id{0};
  Id product_id{0};
  Id admin_id{0};
  AuditResult result{AuditResult::kApproved};
  std::string reason;
  std::int64_t created_at{0};
};

struct Reservation {
  Id id{0};
  Id product_id{0};
  Id buyer_id{0};
  std::string contact;
  std::string delivery_method;
  ReservationStatus status{ReservationStatus::kPending};
  std::string cancel_reason;
  std::string idempotency_key;  // 幂等键（REQ-019）
  std::int64_t created_at{0};
  std::int64_t confirmed_at{0};
  std::int64_t finish_requested_at{0};  // 卖家请求完成的时刻

  bool IsActive() const {
    return status == ReservationStatus::kPending ||
           status == ReservationStatus::kConfirmed;
  }
};

struct OperationLog {
  Id id{0};
  Id operator_id{0};
  std::string object_type;  // "product" / "reservation" / "user"
  Id object_id{0};
  std::string action;
  std::string from_status;
  std::string to_status;
  std::int64_t created_at{0};
};

// 内存数据库。所有实体按主键存放，辅以必要的索引。
class Database {
 public:
  Id NextId();

  // ---- 用户 ----
  User* FindUser(Id id);
  const User* FindUser(Id id) const;
  User* FindUserByAccount(const std::string& account);
  bool AddUser(const User& user);
  std::vector<User> AllUsers() const;

  // ---- 商品 ----
  Product* FindProduct(Id id);
  const Product* FindProduct(Id id) const;
  bool AddProduct(const Product& product);
  std::vector<Product> AllProducts() const;
  std::vector<Product> ProductsBySeller(Id seller_id) const;

  // ---- 预约 ----
  Reservation* FindReservation(Id id);
  const Reservation* FindReservation(Id id) const;
  bool AddReservation(const Reservation& reservation);
  std::vector<Reservation> ReservationsByProduct(Id product_id) const;
  std::vector<Reservation> AllReservations() const;
  const Reservation* ActiveReservationOf(Id product_id) const;

  // ---- 审核记录与日志 ----
  void AddAuditRecord(const AuditRecord& record);
  std::vector<AuditRecord> AuditsOf(Id product_id) const;
  void AddLog(const OperationLog& log);
  std::vector<OperationLog> AllLogs() const;

 private:
  Id next_id_{1};
  std::unordered_map<Id, User> users_;
  std::unordered_map<Id, Product> products_;
  std::unordered_map<Id, Reservation> reservations_;
  std::vector<AuditRecord> audits_;
  std::vector<OperationLog> logs_;
};

}  // namespace trade

#endif  // LAB3_CODE_INCLUDE_TRADE_MODEL_HPP_
