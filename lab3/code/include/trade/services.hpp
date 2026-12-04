// Copyright 2026 王龙翔. All rights reserved.
// 服务层：用户、商品、审核、预约、查询统计。服务只依赖 Database 与 Clock，
// 不依赖具体存储与界面，便于单元测试。

#ifndef LAB3_CODE_INCLUDE_TRADE_SERVICES_HPP_
#define LAB3_CODE_INCLUDE_TRADE_SERVICES_HPP_

#include <cstdint>
#include <map>
#include <string>
#include <vector>
#include "trade/core.hpp"
#include "trade/model.hpp"


namespace trade {

// 日志服务：追加写，不阻塞主流程（REQ-016 的异常约定）。
class LogService {
 public:
  LogService(Database* db, const Clock* clock) : db_(db), clock_(clock) {}

  void Append(Id operator_id, const std::string& object_type, Id object_id,
              const std::string& action, const std::string& from_status,
              const std::string& to_status);

  std::vector<OperationLog> Query(Id operator_id) const;
  std::size_t Count() const;

  // 日志写入失败计数：主流程不因此失败，但会计数供告警。
  int failure_count() const { return failure_count_; }

 private:
  Database* db_;
  const Clock* clock_;
  int failure_count_{0};
};

// 应用上下文：把依赖装配在一起，避免各服务各自持有全局状态。
struct AppContext {
  Database db;
  SystemClock system_clock;
  const Clock* clock{&system_clock};

  explicit AppContext(const Clock* custom = nullptr) {
    if (custom != nullptr) {
      clock = custom;
    }
  }
};

// 用户与权限（REQ-001、REQ-002）。
class UserService {
 public:
  UserService(Database* db, const Clock* clock, LogService* log)
      : db_(db), clock_(clock), log_(log) {}

  Result<User> Register(const std::string& account, const std::string& password,
                        const std::string& nickname, Role role);

  Result<User> Login(const std::string& account, const std::string& password);

  // 管理员首次登录后必须改密（REQ-001）。
  Status ChangePassword(Id user_id, const std::string& old_password,
                        const std::string& new_password);

  // 由超级管理员在后台新增管理员账号。
  Result<User> CreateAdmin(Id operator_id, const std::string& account,
                           const std::string& initial_password,
                           const std::string& nickname);

  // 首次部署引导：系统中还没有任何管理员时，允许创建第一个超管。
  // 之后该入口自动失效，避免绕过权限。
  Result<User> BootstrapAdmin(const std::string& account,
                              const std::string& initial_password,
                              const std::string& nickname);

  bool HasAnyAdmin() const;

  static bool HasRole(const User& user, Role role);
  static std::string HashPassword(const std::string& raw);

 private:
  Database* db_;
  const Clock* clock_;
  LogService* log_;
};

// 商品管理（REQ-003 ~ REQ-008、REQ-024）。
class ProductService {
 public:
  ProductService(Database* db, const Clock* clock, LogService* log)
      : db_(db), clock_(clock), log_(log) {}

  Result<Product> CreateDraft(Id seller_id, const std::string& title,
                              const std::string& description,
                              std::int64_t price_cents,
                              const std::string& category);

  Status AddImage(Id operator_id, Id product_id, const std::string& url,
                  std::int64_t size_bytes, const std::string& format);

  Status SubmitForReview(Id operator_id, Id product_id);

  Result<Product> Approve(Id admin_id, Id product_id);
  Result<Product> Reject(Id admin_id, Id product_id, const std::string& reason);

  // 修改已发布商品：有有效预约时禁止改价（REQ-006）。
  Result<Product> Modify(Id operator_id, Id product_id,
                         const std::string& title,
                         const std::string& description,
                         std::int64_t price_cents, int expected_version);

  // 下架：有有效预约时必须先取消（REQ-007）。
  Result<Product> TakeOffline(Id operator_id, Id product_id,
                              const std::string& reason);

  // 违规下架：管理员专用，联动取消有效预约（REQ-008）。
  Result<Product> ViolationOffline(Id admin_id, Id product_id,
                                   const std::string& reason);

  const Product* Get(Id product_id) const;

  // 预约状态联动入口：由 ReservationService 调用，仍然走同一张状态机表，
  // 避免两处各写一份状态判断。
  Status ApplyReservationStatus(Id product_id, ProductStatus target,
                                const std::string& action, Id operator_id);

 private:
  Status Transit(Product* product, ProductStatus target,
                 const std::string& action, Id operator_id);

  Database* db_;
  const Clock* clock_;
  LogService* log_;
};

// 预约与交易（REQ-010 ~ REQ-015、REQ-019、REQ-020）。
class ReservationService {
 public:
  ReservationService(Database* db, const Clock* clock, LogService* log,
                     ProductService* products)
      : db_(db), clock_(clock), log_(log), products_(products) {}

  // 发起预约：唯一有效预约 + 幂等 + 版本校验。
  Result<Reservation> Create(Id buyer_id, Id product_id,
                             const std::string& contact,
                             const std::string& delivery_method,
                             int expected_version,
                             const std::string& idempotency_key);

  Result<Reservation> Cancel(Id operator_id, Id reservation_id,
                             const std::string& reason);

  Result<Reservation> Confirm(Id operator_id, Id reservation_id);

  Result<Reservation> Reject(Id operator_id, Id reservation_id,
                             const std::string& reason);

  // 买家确认完成。
  Result<Reservation> Complete(Id operator_id, Id reservation_id);

  // 卖家请求完成，开始 48 小时计时。
  Result<Reservation> RequestComplete(Id operator_id, Id reservation_id);

  // 买家点“未收到”，撤回请求并暂停计时。
  Result<Reservation> WithdrawCompleteRequest(Id operator_id,
                                              Id reservation_id);

  // 定时任务入口：扫描到期预约并自动成交。
  int AutoCompleteTick();

  const Reservation* Get(Id reservation_id) const;

 private:
  Result<Reservation> ApplyProductStatus(Reservation* reservation,
                                         ProductStatus target,
                                         const std::string& action,
                                         Id operator_id);

  Database* db_;
  const Clock* clock_;
  LogService* log_;
  ProductService* products_;
};

// 查询与统计（REQ-009、REQ-015）。
class QueryService {
 public:
  explicit QueryService(const Database* db) : db_(db) {}

  struct Filter {
    std::string keyword;
    std::string category;
    std::int64_t min_price_cents{-1};
    std::int64_t max_price_cents{-1};
    bool only_published{true};
  };

  std::vector<Product> Search(const Filter& filter) const;

  // 各状态商品数量。
  std::map<ProductStatus, int> CountByStatus() const;

  // 分类发布量（仅统计发布过或正在公开的商品）。
  std::map<std::string, int> CountByCategory() const;

  // 预约成功率：已完成 / 有效预约总数，分母为 0 时返回 -1 表示“—”。
  double ReservationSuccessRate() const;

  int ReservationCountOf(Id seller_id) const;

 private:
  const Database* db_;
};

}  // namespace trade

#endif  // LAB3_CODE_INCLUDE_TRADE_SERVICES_HPP_
