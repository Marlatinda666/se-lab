# -*- coding: utf-8 -*-
"""生成实验二的 PlantUML 图：写 .puml 并调用本地 plantuml.jar 渲染 .png"""
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
UML = os.path.join(HERE, "UML")
JAR = os.path.join(HERE, "plantuml.jar")
os.makedirs(UML, exist_ok=True)

HEAD = """@startuml {name}
!pragma layout smetana
skinparam dpi 180
skinparam backgroundColor white
skinparam defaultFontName "Microsoft YaHei"
skinparam shadowing false
skinparam classAttributeIconSize 0
skinparam packageStyle rectangle
hide circle
"""

DIAGRAMS = {}

# ---------------------------------------------------------------- 1 类图
DIAGRAMS["UML类图"] = HEAD.format(name="UML类图") + """
title 二手交易系统 类图（领域模型）

package "用户与权限" {
  class 用户 {
    - id : Long
    - 手机号 : String
    - 邮箱 : String
    - 密码哈希 : String
    - 昵称 : String
    - 角色 : Role
    - 状态 : AccountStatus
    - 创建时间 : DateTime
    + 注册()
    + 登录()
    + 修改密码()
  }
  enum Role {
    买家
    卖家
    管理员
  }
  enum AccountStatus {
    正常
    已锁定
  }
}

package "商品管理" {
  class 商品 {
    - id : Long
    - 标题 : String
    - 描述 : Text
    - 价格 : Decimal
    - 分类 : Category
    - 状态 : ProductStatus
    - 版本号 : Integer
    - 卖家 : 用户
    + 保存草稿()
    + 提交审核()
    + 修改信息()
    + 下架()
    + 修改状态()
  }
  class 商品图片 {
    - id : Long
    - 序号 : Integer
    - 地址 : String
    - 大小 : Integer
    - 格式 : String
  }
  class 审核记录 {
    - id : Long
    - 结果 : AuditResult
    - 原因 : String
    - 审核人 : 用户
    - 审核时间 : DateTime
  }
  enum ProductStatus {
    草稿
    待审核
    已驳回
    已发布
    已预约
    已成交
    已下架
    违规下架
  }
  enum AuditResult {
    通过
    驳回
  }
  class 分类 {
    - id : Long
    - 名称 : String
    - 父分类 : Category
  }
}

package "预约与交易" {
  class 预约 {
    - id : Long
    - 买家 : 用户
    - 商品 : 商品
    - 联系方式 : String
    - 交付方式 : String
    - 状态 : ReservationStatus
    - 取消原因 : String
    - 幂等键 : String
    - 创建时间 : DateTime
    + 发起()
    + 取消()
    + 卖家确认()
    + 卖家拒绝()
    + 请求完成()
    + 自动完成()
  }
  enum ReservationStatus {
    待确认
    已确认
    已取消
    已拒绝
    已完成
  }
}

package "审计与通知" {
  class 操作日志 {
    - id : Long
    - 操作人 : 用户
    - 对象类型 : String
    - 对象ID : Long
    - 动作 : String
    - 前状态 : String
    - 后状态 : String
    - 发生时间 : DateTime
  }
  class 通知 {
    - id : Long
    - 接收人 : 用户
    - 类型 : String
    - 内容 : String
    - 已读 : Boolean
  }
}

用户 "1" --> "*" 商品 : 发布
商品 "1" *-- "1..9" 商品图片 : 包含
商品 "1" --> "*" 审核记录 : 审核历史
审核记录 "*" --> "1" 用户 : 审核人
商品 "1" --> "*" 分类 : 归属
用户 "1" --> "*" 预约 : 发起
商品 "1" --> "0..1" 预约 : 当前有效
用户 "1" --> "*" 操作日志 : 操作人
用户 "1" --> "*" 通知 : 接收
@enduml
"""

# ---------------------------------------------------------------- 2 组件图
DIAGRAMS["UML组件图"] = HEAD.format(name="UML组件图") + """
title 二手交易系统 组件图（模块划分与交互）

package "表现层" {
  [买家 / 卖家 Web 前端] as FE1
  [管理员后台] as FE2
}

package "接入层" {
  [API 网关\\n认证 · 鉴权 · 限流] as GW
}

package "应用层" {
  [用户服务\\n注册登录 / 角色权限] as US
  [商品服务\\n草稿 / 发布 / 修改 / 下架] as PS
  [审核服务\\n审核通过 / 驳回 / 违规处理] as AS
  [预约交易服务\\n预约 / 确认 / 完成] as RS
  [查询统计服务\\n多条件查询 / 统计汇总] as QS
  [日志审计服务\\n操作留痕 / 归档查询] as LS
}

package "基础设施" {
  database "MySQL 8.0\\n业务库" as DB
  [对象存储\\n商品图片] as OSS
  [定时任务\\n超时自动完成] as CRON
  [缓存 Redis] as CACHE
}

FE1 --> GW : HTTPS
FE2 --> GW : HTTPS

GW --> US
GW --> PS
GW --> AS
GW --> RS
GW --> QS

US --> DB
PS --> DB
AS --> DB
RS --> DB
QS --> CACHE : 读缓存

RS ..> PS : 联动商品状态
RS ..> LS : 记录预约/成交
AS ..> PS : 审核结果驱动状态
AS ..> LS : 记录审核/违规

PS --> OSS : 图片读写
CRON --> RS : 48 小时计时
CRON --> DB
AS ..> US : 校验角色

note right of RS
  同一商品仅允许一条有效预约：
  通过数据库唯一索引 + 乐观锁版本号保证
end note
@enduml
"""

# ---------------------------------------------------------------- 3 用例图
DIAGRAMS["UML用例图"] = HEAD.format(name="UML用例图") + """
title 二手交易系统 用例图

left to right direction
skinparam packageStyle rectangle
skinparam nodesep 18
skinparam ranksep 42

actor "买家" as B
actor "卖家" as S
actor "管理员" as A

rectangle "买家功能" {
  usecase "注册 / 登录" as UC01
  usecase "多条件查询商品" as UC02
  usecase "查看商品详情" as UC03
  usecase "发起预约" as UC04
  usecase "取消预约" as UC05
  usecase "确认交易完成" as UC06
}

rectangle "卖家功能" {
  usecase "创建 / 编辑草稿" as UC07
  usecase "提交审核" as UC08
  usecase "修改已发布商品" as UC09
  usecase "下架商品" as UC10
  usecase "确认 / 拒绝预约" as UC11
}

rectangle "管理员功能" {
  usecase "审核商品" as UC12
  usecase "违规下架处理" as UC13
  usecase "查看统计汇总" as UC14
  usecase "查询操作日志" as UC15
}

rectangle "公共校验" {
  usecase "校验商品唯一有效预约" as UC16
  usecase "拒绝重复提交" as UC17
}

B --> UC01
B --> UC02
B --> UC03
B --> UC04
B --> UC05
B --> UC06

S --> UC01
S --> UC07
S --> UC08
S --> UC09
S --> UC10
S --> UC11

A --> UC01
A --> UC12
A --> UC13
A --> UC14
A --> UC15

UC04 ..> UC16 : include
UC04 ..> UC17 : include
UC11 ..> UC17 : include
UC10 ..> UC05 : include\\n有预约须先取消
@enduml
"""

# ---------------------------------------------------------------- 4 状态图
DIAGRAMS["UML状态图"] = HEAD.format(name="UML状态图") + """
title 二手交易系统 商品状态图

[*] --> 草稿 : 卖家创建商品
草稿 --> 待审核 : 提交审核
待审核 --> 已发布 : 管理员通过
待审核 --> 已驳回 : 管理员驳回（需填原因）
已驳回 --> 待审核 : 修改后重新提交
已发布 --> 已预约 : 买家预约
已预约 --> 已发布 : 取消预约（买家/卖家）
已预约 --> 已成交 : 买家确认完成
已预约 --> 已成交 : 卖家请求完成\\n48 小时无异议自动完成
已发布 --> 已下架 : 卖家下架
已预约 --> 已下架 : 先取消预约再下架
已发布 --> 违规下架 : 管理员违规处理
已预约 --> 违规下架 : 管理员违规处理
已成交 --> [*] : 终态
已下架 --> [*] : 须重新提交审核
违规下架 --> [*] : 须管理员复核

note right of 已成交
  终态：不可回退
end note
note right of 已下架
  无直接出口：
  不能直接重新发布
end note
@enduml
"""

# ---------------------------------------------------------------- 5 时序图
DIAGRAMS["UML时序图"] = HEAD.format(name="UML时序图") + """
title 二手交易系统 时序图：并发预约与重复提交

actor "买家 A" as A
actor "买家 B" as B
participant "浏览器" as WEB
participant "API 网关" as GW
participant "预约交易服务" as RS
participant "商品服务" as PS
database "MySQL" as DB
participant "日志审计服务" as LS

A -> WEB : 点击「预约」
WEB -> GW : POST /reservations\\n(幂等键, 商品版本号)
GW -> RS : 转发（携带用户身份）

RS -> DB : 查询幂等键是否已存在
alt 幂等键已存在
  DB --> RS : 命中历史记录
  RS --> A : 返回首次结果（不新增）
else 首次提交
  RS -> DB : BEGIN
  RS -> PS : 校验商品状态 = 已发布
  PS --> RS : 状态与版本号
  RS -> DB : SELECT ... FOR UPDATE 商品行
  RS -> DB : INSERT 预约\\n(唯一索引: product_id + active)
  alt 唯一索引冲突
    DB --> RS : Duplicate Key
    RS -> DB : ROLLBACK
    RS --> A : 409 商品已被预约
  else 写入成功
    RS -> PS : 商品状态 → 已预约
    RS -> DB : COMMIT
    RS -> LS : 记录预约日志（含前后状态）
    RS --> A : 201 预约成功
  end
end

B -> GW : 同时发起预约
GW -> RS : 转发
RS -> DB : SELECT ... FOR UPDATE（等待行锁）
DB --> RS : 商品已被预约
RS --> B : 409 商品已被预约（未写入）
@enduml
"""

if __name__ == "__main__":
    files = []
    for name, src in DIAGRAMS.items():
        p = os.path.join(UML, name + ".puml")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(src.strip() + "\n")
        files.append(p)
        print("wrote", p)

    r = subprocess.run(
        ["java", "-jar", JAR, "-tpng", "-charset", "UTF-8"] + files,
        capture_output=True, text=True, cwd=UML,
    )
    print("plantuml exit:", r.returncode)
    if r.stdout.strip():
        print(r.stdout[:2000])
    if r.stderr.strip():
        print(r.stderr[:2000])

    for name in DIAGRAMS:
        png = os.path.join(UML, name + ".png")
        print(f"  {name}.png", os.path.getsize(png) if os.path.exists(png) else "缺失")
