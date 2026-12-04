// Copyright 2026 王龙翔. All rights reserved.
// 操作日志服务：六类关键操作留痕（REQ-016）。

#include <string>
#include <vector>
#include "trade/services.hpp"

namespace trade {

void LogService::Append(Id operator_id, const std::string& object_type,
                        Id object_id, const std::string& action,
                        const std::string& from_status,
                        const std::string& to_status) {
  if (db_ == nullptr) {
    ++failure_count_;
    return;
  }
  OperationLog log;
  log.id = db_->NextId();
  log.operator_id = operator_id;
  log.object_type = object_type;
  log.object_id = object_id;
  log.action = action;
  log.from_status = from_status;
  log.to_status = to_status;
  log.created_at = clock_ != nullptr ? clock_->NowSeconds() : 0;
  db_->AddLog(log);
}

std::vector<OperationLog> LogService::Query(Id operator_id) const {
  std::vector<OperationLog> out;
  if (db_ == nullptr) {
    return out;
  }
  for (const auto& log : db_->AllLogs()) {
    if (operator_id == 0 || log.operator_id == operator_id) {
      out.push_back(log);
    }
  }
  return out;
}

std::size_t LogService::Count() const {
  return db_ == nullptr ? 0 : db_->AllLogs().size();
}

}  // namespace trade
