// Copyright 2026 王龙翔. All rights reserved.
// 用户与权限单元测试（REQ-001、REQ-002）。

#include <string>

#include "tests/harness.hpp"
#include "trade/services.hpp"

namespace {

trade::AppContext MakeContext() { return trade::AppContext(); }

}  // namespace

TEST_CASE(User_RegisterAndLogin) {
  trade::AppContext ctx;
  trade::LogService log(&ctx.db, ctx.clock);
  trade::UserService users(&ctx.db, ctx.clock, &log);

  auto reg = users.Register("buyer@nju.edu.cn", "pass1234", "王同学",
                            trade::Role::kBuyer);
  CHECK(reg.ok);
  CHECK_EQ(reg.value.email, std::string("buyer@nju.edu.cn"));

  auto login_ok = users.Login("buyer@nju.edu.cn", "pass1234");
  CHECK(login_ok.ok);

  auto login_bad = users.Login("buyer@nju.edu.cn", "wrong-pass");
  CHECK(!login_bad.ok);
  CHECK(login_bad.code == trade::ErrorCode::kUnauthorized);
}

TEST_CASE(User_DuplicateAccountRejected) {
  trade::AppContext ctx;
  trade::LogService log(&ctx.db, ctx.clock);
  trade::UserService users(&ctx.db, ctx.clock, &log);

  CHECK(users.Register("13800000001", "pass1234", "A", trade::Role::kSeller).ok);
  auto second = users.Register("13800000001", "pass1234", "B", trade::Role::kSeller);
  CHECK(!second.ok);
  CHECK(second.code == trade::ErrorCode::kConflict);
}

TEST_CASE(User_SelfServiceAdminForbidden) {
  trade::AppContext ctx;
  trade::LogService log(&ctx.db, ctx.clock);
  trade::UserService users(&ctx.db, ctx.clock, &log);

  auto admin = users.Register("root@nju.edu.cn", "pass1234", "X", trade::Role::kAdmin);
  CHECK(!admin.ok);
  CHECK(admin.code == trade::ErrorCode::kForbidden);
}

TEST_CASE(User_LockAfterFiveFailures) {
  trade::AppContext ctx;
  trade::LogService log(&ctx.db, ctx.clock);
  trade::UserService users(&ctx.db, ctx.clock, &log);

  auto reg = users.Register("13800000002", "pass1234", "A", trade::Role::kSeller);
  CHECK(reg.ok);
  for (int i = 0; i < 4; ++i) {
    CHECK(!users.Login("13800000002", "bad").ok);
  }
  auto fifth = users.Login("13800000002", "bad");
  CHECK(!fifth.ok);
  CHECK(fifth.code == trade::ErrorCode::kForbidden);

  // 锁定后即使密码正确也不能登录。
  auto after_lock = users.Login("13800000002", "pass1234");
  CHECK(!after_lock.ok);
}

TEST_CASE(User_BootstrapAndCreateAdmin) {
  trade::AppContext ctx;
  trade::LogService log(&ctx.db, ctx.clock);
  trade::UserService users(&ctx.db, ctx.clock, &log);

  auto seller = users.Register("13800000003", "pass1234", "卖家", trade::Role::kSeller);
  CHECK(seller.ok);

  // 无管理员时允许引导创建第一个超管。
  auto boot = users.BootstrapAdmin("admin@nju.edu.cn", "admin123", "超管");
  CHECK(boot.ok);
  CHECK(users.HasAnyAdmin());

  // 第二次引导应被拒绝。
  auto boot2 = users.BootstrapAdmin("admin2@nju.edu.cn", "admin123", "超管2");
  CHECK(!boot2.ok);
  CHECK(boot2.code == trade::ErrorCode::kForbidden);

  // 卖家无权创建管理员。
  auto by_seller = users.CreateAdmin(seller.value.id, "ops@nju.edu.cn", "admin123", "审核员");
  CHECK(!by_seller.ok);

  // 超管可以创建。
  auto by_admin = users.CreateAdmin(boot.value.id, "ops@nju.edu.cn", "admin123", "审核员");
  CHECK(by_admin.ok);
  CHECK(by_admin.value.must_change_password);
}

TEST_CASE(User_ChangePasswordClearsMustChangeFlag) {
  trade::AppContext ctx;
  trade::LogService log(&ctx.db, ctx.clock);
  trade::UserService users(&ctx.db, ctx.clock, &log);

  auto boot = users.BootstrapAdmin("admin@nju.edu.cn", "admin123", "超管");
  CHECK(boot.ok);

  auto bad = users.ChangePassword(boot.value.id, "wrong", "newpass123");
  CHECK(!bad.ok);

  auto good = users.ChangePassword(boot.value.id, "admin123", "newpass123");
  CHECK(good.ok);
  CHECK(!ctx.db.FindUser(boot.value.id)->must_change_password);
}
