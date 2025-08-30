# 🐳 《默片》Docker 文件总结

## 📁 文件清单

本目录包含完整的 Docker 部署配置，支持开发和生产环境：

### 🔧 核心配置文件

| 文件 | 说明 | 用途 |
|------|------|------|
| `Dockerfile` | 生产环境镜像构建文件 | 多阶段构建，优化镜像大小 |
| `Dockerfile.dev` | 开发环境镜像构建文件 | 支持热重载和调试 |
| `docker-compose.yml` | 生产环境编排文件 | 包含后端、MySQL、Redis、Nginx |
| `docker-compose.dev.yml` | 开发环境编排文件 | 开发环境服务配置 |
| `.dockerignore` | Docker 忽略文件 | 优化构建过程，排除不必要文件 |

### 🚀 部署和运维

| 文件 | 说明 | 用途 |
|------|------|------|
| `docker-deploy.sh` | Docker 部署脚本 | 一键部署、管理服务 |
| `Makefile` | 简化操作命令 | 提供便捷的 make 命令 |
| `nginx.conf` | Nginx 配置文件 | 反向代理、SSL、负载均衡 |
| `curl-format.txt` | curl 性能测试格式 | API 性能测试 |

### 📚 文档

| 文件 | 说明 | 用途 |
|------|------|------|
| `DOCKER_DEPLOY.md` | 详细部署指南 | 完整的部署和运维文档 |
| `DOCKER_SUMMARY.md` | 本文档 | Docker 文件说明总结 |

## 🏗️ 架构设计

### 生产环境架构
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Nginx     │    │   MySQL     │    │   Redis     │
│  (80/443)   │    │   (3306)    │    │   (6379)    │
└─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │
       └───────────────────┼───────────────────┘
                           │
                   ┌─────────────┐
                   │   Backend   │
                   │   (5000)    │
                   └─────────────┘
```

### 开发环境架构
```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Backend   │    │   MySQL     │    │   Redis     │
│   (5001)    │    │   (3307)    │    │   (6380)    │
└─────────────┘    └─────────────┘    └─────────────┘
```

## 🚀 快速使用

### 1. 生产环境部署
```bash
# 构建并启动
make build
make start
make init-db

# 或者使用脚本
./docker-deploy.sh build
./docker-deploy.sh start
./docker-deploy.sh init-db
```

### 2. 开发环境部署
```bash
# 启动开发环境
make dev

# 或者使用脚本
./docker-deploy.sh dev
```

### 3. 常用操作
```bash
# 查看帮助
make help
./docker-deploy.sh help

# 查看状态
make status
./docker-deploy.sh status

# 查看日志
make logs
./docker-deploy.sh logs

# 进入容器
make shell
./docker-deploy.sh shell
```

## 🔧 配置说明

### 环境变量
所有配置通过环境变量管理，主要配置项：

- **Flask 配置**: `FLASK_ENV`, `SECRET_KEY`
- **数据库配置**: `DATABASE_URL`
- **Redis 配置**: `REDIS_URL`
- **微信小程序配置**: `WECHAT_APP_ID`, `WECHAT_APP_SECRET`
- **腾讯云COS配置**: `COS_SECRET_ID`, `COS_SECRET_KEY`
- **帧系统配置**: `INITIAL_FRAMES`, `MIN_FRAME_COST`, `MAX_FRAME_COST`

### 数据持久化
- MySQL 数据: `mysql_data` 卷
- Redis 数据: `redis_data` 卷
- 应用日志: `./logs` 目录
- 上传文件: `./uploads` 目录

### 网络配置
- 生产环境: 端口 5000, 3306, 6379
- 开发环境: 端口 5001, 3307, 6380
- Nginx: 端口 80, 443 (可选)

## 🛡️ 安全特性

### 1. 镜像安全
- 使用官方 Python slim 镜像
- 多阶段构建减少攻击面
- 非 root 用户运行
- 最小化系统依赖

### 2. 网络安全
- 容器间网络隔离
- 只暴露必要端口
- Nginx 安全头配置
- SSL/TLS 支持

### 3. 数据安全
- 环境变量管理敏感信息
- 数据库密码加密
- 日志不记录敏感数据
- 定期备份支持

## 📊 监控和维护

### 健康检查
- 容器级别健康检查
- API 端点健康检查
- 数据库连接检查
- Redis 连接检查

### 日志管理
- 结构化日志输出
- 日志轮转配置
- 错误日志监控
- 性能日志分析

### 性能优化
- Gunicorn 多进程配置
- Redis 缓存支持
- Nginx 反向代理
- Gzip 压缩

## 🔄 部署流程

### 开发流程
1. 代码开发
2. 本地测试 (`make dev`)
3. 单元测试 (`make test`)
4. 提交代码

### 生产部署
1. 构建镜像 (`make build`)
2. 启动服务 (`make start`)
3. 初始化数据库 (`make init-db`)
4. 健康检查 (`make health`)
5. 监控服务 (`make status`)

### 更新流程
1. 拉取最新代码
2. 构建新镜像 (`make build`)
3. 更新服务 (`make update`)
4. 验证服务 (`make health`)

## 🛠️ 故障排除

### 常见问题
1. **容器启动失败**: 检查端口占用和资源
2. **数据库连接失败**: 检查环境变量和网络
3. **API 响应慢**: 检查数据库和 Redis 性能
4. **内存不足**: 调整容器资源限制

### 调试工具
- `make shell`: 进入容器调试
- `make logs`: 查看实时日志
- `make health`: 健康检查
- `make resources`: 资源使用情况

## 📈 扩展性

### 水平扩展
- 支持多后端实例
- Nginx 负载均衡
- Redis 集群支持
- 数据库读写分离

### 垂直扩展
- 容器资源限制配置
- 数据库连接池优化
- 缓存策略优化
- 监控指标扩展

---

**《默片》项目组**  
*一部只属于你的无声电影，正在拍摄*
