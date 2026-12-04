// Copyright 2026 王龙翔. All rights reserved.
// 基础类型：角色、状态枚举、错误码、结果类型与时钟抽象。
// 对应实验一需求：REQ-002（角色）、REQ-010~REQ-013（预约状态）。

#ifndef LAB3_CODE_INCLUDE_TRADE_CORE_HPP_
#define LAB3_CODE_INCLUDE_TRADE_CORE_HPP_

#include <chrono>
#include <cstdint>
#include <string>
#include <utility>
#include <vector>

namespace trade {

using Id = std::int64_t;

// 用户角色，对应 REQ-002。
enum class Role { kBuyer, kSeller, kAdmin };

// 商品八种状态，对应实验一附录 B。
enum class ProductStatus {
  kDraft,
  kPendingReview,
  kRejected,
  kPublished,
  kReserved,
  kSold,
  kOffline,
  kViolationOffline,
};

// 预约五种状态。
enum class ReservationStatus {
  kPending,
  kConfirmed,
  kCancelled,
  kRejected,
  kCompleted,
};

// 审核结论。
enum class AuditResult { kApproved, kRejected };

// 错误码。与 HTTP 语义对齐，便于后续实现 Web 层。
enum class ErrorCode {
  kOk = 0,
  kInvalidArgument = 1,
  kUnauthorized = 2,
  kForbidden = 3,
  kNotFound = 4,
  kConflict = 5,
  kStaleVersion = 6,
  kStateViolation = 7,
};

const char* ToString(Role value);
const char* ToString(ProductStatus value);
const char* ToString(ReservationStatus value);
const char* ToString(AuditResult value);
const char* ToString(ErrorCode value);

// 统一返回结构：成功时携带值，失败时携带错误码与说明。
template <typename T>
struct Result {
  bool ok{false};
  ErrorCode code{ErrorCode::kOk};
  std::string message;
  T value{};

  static Result Success(T v) {
    Result r;
    r.ok = true;
    r.value = std::move(v);
    return r;
  }
  static Result Failure(ErrorCode c, std::string msg) {
    Result r;
    r.ok = false;
    r.code = c;
    r.message = std::move(msg);
    return r;
  }
};

// 无返回值的特化用法：用 bool 承载。
using Status = Result<bool>;

inline Status Ok() { return Status::Success(true); }
inline Status Fail(ErrorCode code, std::string message) {
  return Status::Failure(code, std::move(message));
}

// 时钟抽象。真实现取系统时间，测试用 FakeClock 推进，
// 使“48 小时自动完成”与“24 小时幂等窗口”可以被确定性地验证。
class Clock {
 public:
  virtual ~Clock() = default;
  virtual std::int64_t NowSeconds() const = 0;
};

class SystemClock : public Clock {
 public:
  std::int64_t NowSeconds() const override {
    return std::chrono::duration_cast<std::chrono::seconds>(
               std::chrono::system_clock::now().time_since_epoch())
        .count();
  }
};

class FakeClock : public Clock {
 public:
  explicit FakeClock(std::int64_t start = 1700000000) : now_(start) {}
  std::int64_t NowSeconds() const override { return now_; }
  void Advance(std::int64_t seconds) { now_ += seconds; }

 private:
  std::int64_t now_{0};
};

}  // namespace trade

#endif  // LAB3_CODE_INCLUDE_TRADE_CORE_HPP_
