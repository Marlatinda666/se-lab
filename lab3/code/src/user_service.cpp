// Copyright 2026 王龙翔. All rights reserved.
// 用户与权限服务（REQ-001、REQ-002）。

#include <iomanip>
#include <sstream>
#include <string>
#include "trade/services.hpp"


namespace trade {

namespace {

constexpr int kMinPasswordLength = 6;
constexpr int kMaxFailedAttempts = 5;
const char kSalt[] = "campus-trade-2026";

}  // namespace

std::string UserService::HashPassword(const std::string& raw) {
  // FNV-1a + 固定盐。教学用途，避免明文落库；生产环境应换 bcrypt/argon2。
  std::uint64_t hash = 1469598103934665603ULL;
  const std::string salted = raw + kSalt;
  for (unsigned char c : salted) {
    hash ^= c;
    hash *= 1099511628211ULL;
  }
  std::ostringstream os;
  os << std::hex << std::setw(16) << std::setfill('0') << hash;
  return os.str();
}

bool UserService::HasRole(const User& user, Role role) {
  return user.role == role && !user.locked;
}

Result<User> UserService::Register(const std::string& account,
                                   const std::string& password,
                                   const std::string& nickname, Role role) {
  if (account.empty()) {
    return Result<User>::Failure(ErrorCode::kInvalidArgument, "账号不能为空");
  }
  if (password.size() < kMinPasswordLength) {
    return Result<User>::Failure(ErrorCode::kInvalidArgument,
                                 "密码至少 6 位");
  }
  if (role == Role::kAdmin) {
    return Result<User>::Failure(ErrorCode::kForbidden,
                                 "管理员账号不开放自助注册");
  }
  if (db_->FindUserByAccount(account) != nullptr) {
    return Result<User>::Failure(ErrorCode::kConflict, "该账号已注册");
  }

  User user;
  user.id = db_->NextId();
  if (account.find('@') != std::string::npos) {
    user.email = account;
  } else {
    user.phone = account;
  }
  user.password_hash = HashPassword(password);
  user.nickname = nickname.empty() ? account : nickname;
  user.role = role;
  user.created_at = clock_->NowSeconds();
  db_->AddUser(user);
  log_->Append(user.id, "user", user.id, "注册", "无", "正常");
  return Result<User>::Success(user);
}

Result<User> UserService::Login(const std::string& account,
                                const std::string& password) {
  User* user = db_->FindUserByAccount(account);
  if (user == nullptr) {
    return Result<User>::Failure(ErrorCode::kUnauthorized, "账号或密码错误");
  }
  if (user->locked) {
    return Result<User>::Failure(ErrorCode::kForbidden,
                                 "账号已锁定，请联系管理员");
  }
  if (user->password_hash != HashPassword(password)) {
    ++user->failed_attempts;
    if (user->failed_attempts >= kMaxFailedAttempts) {
      user->locked = true;
      log_->Append(user->id, "user", user->id, "锁定", "正常", "已锁定");
      return Result<User>::Failure(ErrorCode::kForbidden,
                                   "连续输错 5 次，账号已锁定");
    }
    return Result<User>::Failure(ErrorCode::kUnauthorized, "账号或密码错误");
  }
  user->failed_attempts = 0;
  return Result<User>::Success(*user);
}

Status UserService::ChangePassword(Id user_id, const std::string& old_password,
                                   const std::string& new_password) {
  User* user = db_->FindUser(user_id);
  if (user == nullptr) {
    return Fail(ErrorCode::kNotFound, "用户不存在");
  }
  if (user->password_hash != HashPassword(old_password)) {
    return Fail(ErrorCode::kUnauthorized, "原密码不正确");
  }
  if (new_password.size() < kMinPasswordLength) {
    return Fail(ErrorCode::kInvalidArgument, "新密码至少 6 位");
  }
  user->password_hash = HashPassword(new_password);
  user->must_change_password = false;
  log_->Append(user_id, "user", user_id, "修改密码", "无", "无");
  return Ok();
}

Result<User> UserService::BootstrapAdmin(const std::string& account,
                                         const std::string& initial_password,
                                         const std::string& nickname) {
  if (HasAnyAdmin()) {
    return Result<User>::Failure(ErrorCode::kForbidden,
                                 "系统中已存在管理员，请由管理员新增");
  }
  if (account.empty() || initial_password.size() < kMinPasswordLength) {
    return Result<User>::Failure(ErrorCode::kInvalidArgument,
                                 "账号或初始密码不合法");
  }
  if (db_->FindUserByAccount(account) != nullptr) {
    return Result<User>::Failure(ErrorCode::kConflict, "该账号已存在");
  }

  User user;
  user.id = db_->NextId();
  if (account.find('@') != std::string::npos) {
    user.email = account;
  } else {
    user.phone = account;
  }
  user.password_hash = HashPassword(initial_password);
  user.nickname = nickname.empty() ? account : nickname;
  user.role = Role::kAdmin;
  user.must_change_password = true;
  user.created_at = clock_->NowSeconds();
  db_->AddUser(user);
  log_->Append(0, "user", user.id, "初始化超级管理员", "无", "待改密");
  return Result<User>::Success(user);
}

bool UserService::HasAnyAdmin() const {
  for (const auto& user : db_->AllUsers()) {
    if (user.role == Role::kAdmin) {
      return true;
    }
  }
  return false;
}

Result<User> UserService::CreateAdmin(Id operator_id, const std::string& account,
                                      const std::string& initial_password,
                                      const std::string& nickname) {
  const User* op = db_->FindUser(operator_id);
  if (op == nullptr || op->role != Role::kAdmin) {
    return Result<User>::Failure(ErrorCode::kForbidden, "仅管理员可新增管理员");
  }
  if (account.empty() || initial_password.size() < kMinPasswordLength) {
    return Result<User>::Failure(ErrorCode::kInvalidArgument,
                                 "账号或初始密码不合法");
  }
  if (db_->FindUserByAccount(account) != nullptr) {
    return Result<User>::Failure(ErrorCode::kConflict, "该账号已存在");
  }

  User user;
  user.id = db_->NextId();
  if (account.find('@') != std::string::npos) {
    user.email = account;
  } else {
    user.phone = account;
  }
  user.password_hash = HashPassword(initial_password);
  user.nickname = nickname.empty() ? account : nickname;
  user.role = Role::kAdmin;
  user.must_change_password = true;
  user.created_at = clock_->NowSeconds();
  db_->AddUser(user);
  log_->Append(operator_id, "user", user.id, "新增管理员", "无", "待改密");
  return Result<User>::Success(user);
}

}  // namespace trade
