# 《默片》后端服务

一部只属于你的无声电影，正在拍摄。

## 项目简介

《默片》是一个极简的数字存在主义平台，将人生比作36,500帧的默片，用户通过每日记录一帧来构建自己的生命痕迹。

## 技术栈

- **后端框架**: Python + Flask
- **数据库**: MySQL 8.0
- **ORM**: SQLAlchemy
- **缓存**: Redis
- **认证**: 微信小程序登录
- **存储**: 腾讯云COS（图片存储）

## 项目结构

```
backend/
├── app/                    # 应用主目录
│   ├── __init__.py        # 应用初始化
│   ├── models/            # 数据模型
│   │   ├── __init__.py
│   │   ├── user.py        # 用户模型
│   │   ├── daily_record.py # 每日记录模型
│   │   ├── frame_transaction.py # 帧交易模型
│   │   └── like.py        # 点赞模型
│   ├── api/               # API接口
│   │   ├── __init__.py
│   │   ├── user.py        # 用户相关API
│   │   ├── record.py      # 记录相关API
│   │   └── archive.py     # 档案室API
│   ├── services/          # 业务逻辑服务
│   └── utils/             # 工具函数
│       ├── __init__.py
│       ├── id_generator.py # ID生成器
│       ├── frame_calculator.py # 帧数计算
│       ├── wx_auth.py     # 微信认证
│       └── date_utils.py  # 日期工具
├── config/                # 配置文件
│   ├── __init__.py
│   └── config.py          # 配置类
├── migrations/            # 数据库迁移
│   └── 001_initial_schema.sql
├── tests/                 # 测试文件
├── app.py                 # 应用入口
├── requirements.txt       # 依赖包
├── env.example           # 环境变量示例
└── README.md             # 项目说明
```

## 核心功能

### 1. 用户系统
- 微信小程序登录
- 用户初始化（计算百岁生日和初始帧数）
- 帧数管理

### 2. 记录系统
- 每日记录提交（图文）
- 时间轴显示
- 补签/修改/删除（消耗帧数）

### 3. 点赞系统
- 点赞他人记录（消耗帧数）
- 播放榜统计

### 4. 档案室
- 帧数账户
- 连续记录统计
- 系统信
- 年度默片生成
- 数据导出

## 安装和配置

### 1. 环境要求

- Python 3.8+
- MySQL 8.0+
- Redis 6.0+

### 2. 安装依赖

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 数据库配置

```bash
# 创建数据库
mysql -u root -p
CREATE DATABASE mopian_dev CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE DATABASE mopian_test CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. 环境变量配置

```bash
# 复制环境变量示例文件
cp env.example .env

# 编辑 .env 文件，配置数据库连接等信息
```

### 5. 初始化数据库

```bash
# 使用Flask命令初始化数据库
flask init-db

# 或者直接运行SQL脚本
mysql -u root -p mopian_dev < migrations/001_initial_schema.sql
```

## 运行项目

### 开发环境

```bash
# 启动开发服务器
python app.py

# 或者使用Flask命令
flask run
```

### 生产环境

```bash
# 使用gunicorn启动
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

## API接口文档

### 用户相关

#### 用户初始化
```
POST /api/init-user
Content-Type: application/json

{
  "wx_openid": "oABC123",
  "birth_date": "1990-05-12"
}
```

#### 获取用户信息
```
GET /api/user/{user_id}
```

### 记录相关

#### 获取时间轴
```
GET /api/timeline?user_id={user_id}
```

#### 提交每日记录
```
POST /api/record
Content-Type: application/json

{
  "user_id": "u-123",
  "date": "2025-01-20",
  "text": "今天加班到十点，走出公司，雨停了，月亮在云缝里。",
  "image_url": "https://example.com/image.jpg"
}
```

#### 补签/修改记录
```
POST /api/record/override
Content-Type: application/json

{
  "user_id": "u-123",
  "target_date": "2025-01-19",
  "action": "resent",
  "text": "补签的内容",
  "image_url": "https://example.com/image.jpg"
}
```

#### 点赞记录
```
POST /api/like
Content-Type: application/json

{
  "user_id": "u-123",
  "record_id": "r-456"
}
```

### 档案室相关

#### 获取档案室数据
```
GET /api/archive?user_id={user_id}
```

#### 生成年度默片
```
GET /api/annual-report?user_id={user_id}&year=2025
```

#### 数据导出
```
GET /api/export?user_id={user_id}
```

## 核心机制

### 帧数系统
- 用户注册时获得"已活天数"作为初始帧数
- 补签/修改/删除记录消耗帧数
- 点赞他人记录消耗1帧
- 连续记录获得奖励帧数

### 代价系统
- 补签消耗帧数 = min(100, max(10, floor(sqrt(days_diff) * 5)))
- 越久远的操作代价越高
- 每日最多点赞3次

### 时间轴三段设计
- 已逝（灰白）：出生到昨日，不可操作
- 已录（暖黄）：已记录的日子，可查看
- 未来（淡蓝）：明日到百岁，当前日可录入

## 开发指南

### 添加新API

1. 在 `app/api/` 目录下创建新的蓝图文件
2. 在 `app/__init__.py` 中注册蓝图
3. 添加相应的数据模型（如需要）
4. 编写测试用例

### 数据库迁移

```bash
# 生成迁移文件
flask db migrate -m "描述"

# 应用迁移
flask db upgrade
```

### 运行测试

```bash
# 运行所有测试
pytest

# 运行特定测试
pytest tests/test_user.py
```

## 部署说明

### 云函数部署（推荐）

1. 使用腾讯云函数或阿里云函数计算
2. 配置环境变量
3. 设置触发器（API网关）

### 服务器部署

1. 使用Nginx + Gunicorn
2. 配置SSL证书
3. 设置数据库连接池
4. 配置Redis缓存

## 贡献指南

1. Fork 项目
2. 创建功能分支
3. 提交代码
4. 创建 Pull Request

## 许可证

MIT License

## 联系方式

如有问题，请提交 Issue 或联系开发团队。
