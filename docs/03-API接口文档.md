# 驾校陪练系统 - API 接口文档

## 1. 通用说明

### 1.1 基础信息

| 项目 | 说明 |
|------|------|
| Base URL | `http://localhost:8000/api/v1` |
| 协议 | HTTP/HTTPS |
| 数据格式 | JSON |
| 字符编码 | UTF-8 |

### 1.2 认证方案

使用 JWT (JSON Web Token) 认证：

- 登录成功后返回 `access_token`（有效期 2 小时）和 `refresh_token`（有效期 7 天）
- 需要认证的接口在请求头中携带：`Authorization: Bearer <access_token>`
- Token 过期后使用 refresh_token 换取新的 access_token

### 1.3 统一响应格式

**成功响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": { ... }
}
```

**失败响应**：
```json
{
  "code": 400,
  "message": "错误描述",
  "data": null
}
```

### 1.4 错误码

| 错误码 | 说明 |
|--------|------|
| 200 | 成功 |
| 400 | 请求参数错误 |
| 401 | 未认证 / Token 过期 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 409 | 资源冲突（如预约时段冲突） |
| 500 | 服务器内部错误 |

### 1.5 分页参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| page | int | 1 | 页码 |
| page_size | int | 20 | 每页条数，最大 100 |

**分页响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [ ... ],
    "total": 100,
    "page": 1,
    "page_size": 20
  }
}
```

---

## 2. 认证模块

### 2.1 登录

**POST** `/auth/login`

**请求体**：
```json
{
  "phone": "13800000001",
  "password": "123456"
}
```

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "user": {
      "id": 1,
      "phone": "13800000001",
      "name": "张三",
      "role": "student"
    }
  }
}
```

### 2.2 刷新 Token

**POST** `/auth/refresh`

**请求体**：
```json
{
  "refresh_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer"
  }
}
```

### 2.3 获取当前用户信息

**GET** `/auth/me`

**认证**：需要 Bearer Token

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "phone": "13800000001",
    "name": "张三",
    "role": "student",
    "avatar": "",
    "created_at": "2026-05-01T10:00:00"
  }
}
```

### 2.4 修改个人信息

**PUT** `/auth/me`

**认证**：需要 Bearer Token

**请求体**：
```json
{
  "name": "张三（新）",
  "avatar": "https://example.com/avatar.jpg"
}
```

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "phone": "13800000001",
    "name": "张三（新）",
    "role": "student",
    "avatar": "https://example.com/avatar.jpg"
  }
}
```

---

## 3. 管理员模块

### 3.1 学员管理

#### 3.1.1 创建学员

**POST** `/admin/students`

**权限**：admin

**请求体**：
```json
{
  "phone": "13800000001",
  "password": "123456",
  "name": "张三",
  "id_card": "330102199001011234",
  "license_type": "C1"
}
```

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "user_id": 2,
    "phone": "13800000001",
    "name": "张三",
    "id_card": "330102199001011234",
    "license_type": "C1",
    "remaining_sessions": 0,
    "status": "active",
    "created_at": "2026-05-29T10:00:00"
  }
}
```

#### 3.1.2 获取学员列表

**GET** `/admin/students`

**权限**：admin

**查询参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| keyword | string | 否 | 搜索姓名或手机号 |
| status | string | 否 | 筛选状态 |
| page | int | 否 | 页码，默认 1 |
| page_size | int | 否 | 每页条数，默认 20 |

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "user_id": 2,
        "phone": "13800000001",
        "name": "张三",
        "license_type": "C1",
        "total_sessions": 20,
        "used_sessions": 5,
        "remaining_sessions": 15,
        "status": "active",
        "created_at": "2026-05-01T10:00:00"
      }
    ],
    "total": 50,
    "page": 1,
    "page_size": 20
  }
}
```

#### 3.1.3 获取学员详情

**GET** `/admin/students/{student_id}`

**权限**：admin

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "user_id": 2,
    "phone": "13800000001",
    "name": "张三",
    "id_card": "330102199001011234",
    "license_type": "C1",
    "total_sessions": 20,
    "used_sessions": 5,
    "remaining_sessions": 15,
    "status": "active",
    "created_at": "2026-05-01T10:00:00",
    "recharge_logs": [ ... ],
    "recent_bookings": [ ... ]
  }
}
```

#### 3.1.4 编辑学员

**PUT** `/admin/students/{student_id}`

**权限**：admin

**请求体**：
```json
{
  "name": "张三（新）",
  "id_card": "330102199001011234",
  "license_type": "C2",
  "status": "active"
}
```

#### 3.1.5 删除学员

**DELETE** `/admin/students/{student_id}`

**权限**：admin

**说明**：软删除，将 user.status 设为 disabled

---

### 3.2 教练管理

#### 3.2.1 创建教练

**POST** `/admin/coaches`

**权限**：admin

**请求体**：
```json
{
  "phone": "13900000001",
  "password": "123456",
  "name": "李教练",
  "license_no": "JL20260001",
  "max_daily_sessions": 8,
  "service_areas": ["城东", "城西"]
}
```

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "user_id": 3,
    "phone": "13900000001",
    "name": "李教练",
    "license_no": "JL20260001",
    "max_daily_sessions": 8,
    "service_areas": ["城东", "城西"],
    "status": "active",
    "created_at": "2026-05-29T10:00:00"
  }
}
```

#### 3.2.2 获取教练列表

**GET** `/admin/coaches`

**权限**：admin

**查询参数**：同学员列表

#### 3.2.3 获取教练详情

**GET** `/admin/coaches/{coach_id}`

**权限**：admin

#### 3.2.4 编辑教练

**PUT** `/admin/coaches/{coach_id}`

**权限**：admin

**请求体**：
```json
{
  "name": "李教练（新）",
  "license_no": "JL20260001",
  "max_daily_sessions": 10,
  "service_areas": ["城东", "城西", "城北"],
  "status": "active"
}
```

#### 3.2.5 删除教练

**DELETE** `/admin/coaches/{coach_id}`

**权限**：admin

---

### 3.3 充值管理

#### 3.3.1 学员充值

**POST** `/admin/recharge`

**权限**：admin

**请求体**：
```json
{
  "student_id": 1,
  "amount": 2000.00,
  "price_per_session": 200.00,
  "remark": "首次充值"
}
```

**说明**：`sessions_added = amount / price_per_session`（向下取整）

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "recharge_id": 1,
    "student_id": 1,
    "amount": 2000.00,
    "sessions_added": 10,
    "price_per_session": 200.00,
    "remaining_sessions": 25
  }
}
```

#### 3.3.2 充值记录查询

**GET** `/admin/recharge/{student_id}`

**权限**：admin

**查询参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| start_date | date | 否 | 开始日期 |
| end_date | date | 否 | 结束日期 |
| page | int | 否 | 页码 |
| page_size | int | 否 | 每页条数 |

---

### 3.4 场地管理

#### 3.4.1 创建场地

**POST** `/admin/sites`

**权限**：admin

**请求体**：
```json
{
  "name": "城东训练场",
  "address": "XX市XX区XX路100号",
  "latitude": 30.123456,
  "longitude": 120.123456,
  "capacity": 5,
  "available_slots": [
    {"start": "08:00", "end": "10:00"},
    {"start": "10:00", "end": "12:00"},
    {"start": "14:00", "end": "16:00"},
    {"start": "16:00", "end": "18:00"}
  ]
}
```

#### 3.4.2 获取场地列表

**GET** `/admin/sites`

**权限**：admin

#### 3.4.3 编辑场地

**PUT** `/admin/sites/{site_id}`

**权限**：admin

#### 3.4.4 删除场地

**DELETE** `/admin/sites/{site_id}`

**权限**：admin

---

### 3.5 预约管理（管理员视角）

#### 3.5.1 查看所有预约

**GET** `/admin/bookings`

**权限**：admin

**查询参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| date | date | 否 | 指定日期 |
| student_id | int | 否 | 指定学员 |
| coach_id | int | 否 | 指定教练 |
| status | string | 否 | 筛选状态 |
| page | int | 否 | 页码 |
| page_size | int | 否 | 每页条数 |

#### 3.5.2 管理员取消预约

**POST** `/admin/bookings/{booking_id}/cancel`

**权限**：admin

**请求体**：
```json
{
  "cancel_reason": "管理员取消"
}
```

---

### 3.6 数据看板

#### 3.6.1 看板数据

**GET** `/admin/dashboard`

**权限**：admin

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "today": {
      "total_bookings": 15,
      "completed_bookings": 12,
      "cancelled_bookings": 2,
      "pending_bookings": 1
    },
    "month": {
      "recharge_amount": 50000.00,
      "recharge_count": 25,
      "sessions_consumed": 200
    },
    "overview": {
      "active_students": 80,
      "active_coaches": 10,
      "active_sites": 3
    }
  }
}
```

---

## 4. 学员模块

### 4.1 查看可用时段

**GET** `/student/available`

**权限**：student

**查询参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| date | date | 是 | 预约日期 |
| site_id | int | 否 | 场地 ID，不传则返回所有场地 |

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "date": "2026-05-30",
    "sites": [
      {
        "id": 1,
        "name": "城东训练场",
        "address": "XX市XX区XX路100号",
        "slots": [
          {
            "start": "08:00",
            "end": "10:00",
            "available_coaches": [
              {
                "id": 1,
                "name": "李教练",
                "is_available": true
              },
              {
                "id": 2,
                "name": "王教练",
                "is_available": false
              }
            ]
          }
        ]
      }
    ]
  }
}
```

### 4.2 创建预约

**POST** `/student/bookings`

**权限**：student

**请求体**：
```json
{
  "coach_id": 1,
  "site_id": 1,
  "booking_date": "2026-05-30",
  "start_time": "08:00",
  "end_time": "10:00"
}
```

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "coach_name": "李教练",
    "site_name": "城东训练场",
    "booking_date": "2026-05-30",
    "start_time": "08:00",
    "end_time": "10:00",
    "status": "pending",
    "remaining_sessions": 14
  }
}
```

**错误场景**：
| 场景 | 错误码 | 消息 |
|------|--------|------|
| 课时不足 | 400 | 剩余课时不足，请先充值 |
| 教练时段冲突 | 409 | 该教练在此时段已有预约 |
| 场地满载 | 409 | 该场地此时段已满 |
| 学员时段冲突 | 409 | 您在此时段已有预约 |

### 4.3 我的预约列表

**GET** `/student/bookings`

**权限**：student

**查询参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| status | string | 否 | 筛选状态 |
| page | int | 否 | 页码 |
| page_size | int | 否 | 每页条数 |

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "coach_name": "李教练",
        "site_name": "城东训练场",
        "site_address": "XX市XX区XX路100号",
        "booking_date": "2026-05-30",
        "start_time": "08:00",
        "end_time": "10:00",
        "status": "pending",
        "created_at": "2026-05-29T10:00:00"
      }
    ],
    "total": 5,
    "page": 1,
    "page_size": 20
  }
}
```

### 4.4 取消预约

**POST** `/student/bookings/{booking_id}/cancel`

**权限**：student

**请求体**：
```json
{
  "cancel_reason": "临时有事"
}
```

**说明**：仅 pending / confirmed 状态可取消，取消后退回 1 课时

### 4.5 我的课时信息

**GET** `/student/sessions`

**权限**：student

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total_sessions": 20,
    "used_sessions": 5,
    "remaining_sessions": 15,
    "recharge_logs": [
      {
        "id": 1,
        "amount": 2000.00,
        "sessions_added": 10,
        "created_at": "2026-05-01T10:00:00"
      }
    ]
  }
}
```

---

## 5. 教练模块

### 5.1 我的排课

**GET** `/coach/schedule`

**权限**：coach

**查询参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| date | date | 否 | 指定日期，默认今天 |

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "date": "2026-05-30",
    "bookings": [
      {
        "id": 1,
        "student_name": "张三",
        "student_phone": "13800000001",
        "site_name": "城东训练场",
        "site_address": "XX市XX区XX路100号",
        "start_time": "08:00",
        "end_time": "10:00",
        "status": "pending"
      }
    ],
    "total": 4
  }
}
```

### 5.2 确认预约

**POST** `/coach/bookings/{booking_id}/confirm`

**权限**：coach

**说明**：仅当该预约的教练是当前用户时可操作

### 5.3 拒绝预约

**POST** `/coach/bookings/{booking_id}/reject`

**权限**：coach

**请求体**：
```json
{
  "cancel_reason": "该时段有临时安排"
}
```

**说明**：拒绝后退回学员 1 课时

### 5.4 教练统计

**GET** `/coach/stats`

**权限**：coach

**查询参数**：
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| month | string | 否 | 月份，格式 YYYY-MM，默认当月 |

**响应**：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "month": "2026-05",
    "total_bookings": 40,
    "completed_bookings": 35,
    "cancelled_bookings": 3,
    "total_hours": 70
  }
}
```

---

## 6. 接口汇总

| 模块 | 方法 | 路径 | 权限 | 说明 |
|------|------|------|------|------|
| 认证 | POST | `/auth/login` | 公开 | 登录 |
| | POST | `/auth/refresh` | 公开 | 刷新Token |
| | GET | `/auth/me` | 全部 | 获取个人信息 |
| | PUT | `/auth/me` | 全部 | 修改个人信息 |
| 管理员 | POST | `/admin/students` | admin | 创建学员 |
| | GET | `/admin/students` | admin | 学员列表 |
| | GET | `/admin/students/{id}` | admin | 学员详情 |
| | PUT | `/admin/students/{id}` | admin | 编辑学员 |
| | DELETE | `/admin/students/{id}` | admin | 删除学员 |
| | POST | `/admin/coaches` | admin | 创建教练 |
| | GET | `/admin/coaches` | admin | 教练列表 |
| | GET | `/admin/coaches/{id}` | admin | 教练详情 |
| | PUT | `/admin/coaches/{id}` | admin | 编辑教练 |
| | DELETE | `/admin/coaches/{id}` | admin | 删除教练 |
| | POST | `/admin/recharge` | admin | 学员充值 |
| | GET | `/admin/recharge/{student_id}` | admin | 充值记录 |
| | POST | `/admin/sites` | admin | 创建场地 |
| | GET | `/admin/sites` | admin | 场地列表 |
| | PUT | `/admin/sites/{id}` | admin | 编辑场地 |
| | DELETE | `/admin/sites/{id}` | admin | 删除场地 |
| | GET | `/admin/bookings` | admin | 所有预约 |
| | POST | `/admin/bookings/{id}/cancel` | admin | 取消预约 |
| | GET | `/admin/dashboard` | admin | 数据看板 |
| 学员 | GET | `/student/available` | student | 可用时段 |
| | POST | `/student/bookings` | student | 创建预约 |
| | GET | `/student/bookings` | student | 我的预约 |
| | POST | `/student/bookings/{id}/cancel` | student | 取消预约 |
| | GET | `/student/sessions` | student | 课时信息 |
| 教练 | GET | `/coach/schedule` | coach | 我的排课 |
| | POST | `/coach/bookings/{id}/confirm` | coach | 确认预约 |
| | POST | `/coach/bookings/{id}/reject` | coach | 拒绝预约 |
| | GET | `/coach/stats` | coach | 统计数据 |
