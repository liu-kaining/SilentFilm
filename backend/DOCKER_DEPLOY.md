# 🐳 《默片》Docker 部署指南

## 📋 目录

- [环境要求](#环境要求)
- [快速开始](#快速开始)
- [详细配置](#详细配置)
- [开发环境](#开发环境)
- [生产环境](#生产环境)
- [监控和维护](#监控和维护)
- [故障排除](#故障排除)

## 🔧 环境要求

### 系统要求
- Docker 20.10+
- Docker Compose 2.0+
- 至少 2GB 可用内存
- 至少 10GB 可用磁盘空间

### 网络要求
- 端口 5000 (API 服务)
- 端口 3306 (MySQL)
- 端口 6379 (Redis)
- 端口 80/443 (Nginx，可选)

## 🚀 快速开始

### 1. 克隆项目
```bash
git clone <repository-url>
cd SilentFilm/backend
```

### 2. 配置环境变量
```bash
cp env.example .env
# 编辑 .env 文件，配置数据库、微信小程序等参数
```

### 3. 使用部署脚本
```bash
# 构建镜像
./docker-deploy.sh build

# 启动服务
./docker-deploy.sh start

# 初始化数据库
./docker-deploy.sh init-db
```

### 4. 验证部署
```bash
# 检查服务状态
./docker-deploy.sh status

# 查看日志
./docker-deploy.sh logs

# 测试 API
curl http://localhost:5000/api
```

## ⚙️ 详细配置

### 环境变量配置

编辑 `.env` 文件，配置以下参数：

```bash
# Flask 配置
FLASK_ENV=production
SECRET_KEY=your-secret-key-change-in-production

# 数据库配置
DATABASE_URL=mysql+pymysql://mopian_user:mopian_password@mysql:3306/mopian

# Redis 配置
REDIS_URL=redis://redis:6379/0

# 微信小程序配置
WECHAT_APP_ID=your-wechat-appid
WECHAT_APP_SECRET=your-wechat-secret

# 腾讯云COS配置
COS_SECRET_ID=your-cos-secret-id
COS_SECRET_KEY=your-cos-secret-key
COS_BUCKET=your-cos-bucket
COS_REGION=ap-beijing

# 帧系统配置
INITIAL_FRAMES=10000
MIN_FRAME_COST=10
MAX_FRAME_COST=100
STREAK_REWARD=50
```

### 数据库配置

MySQL 数据库会自动初始化，包含以下表：
- `users` - 用户信息
- `daily_records` - 每日记录
- `frame_transactions` - 帧数交易记录
- `likes` - 点赞记录

### 数据持久化

Docker Compose 配置了以下数据卷：
- `mysql_data` - MySQL 数据
- `redis_data` - Redis 数据
- `./logs` - 应用日志
- `./uploads` - 上传文件

## 🛠️ 开发环境

### 启动开发环境
```bash
# 启动开发环境
./docker-deploy.sh dev

# 查看开发环境日志
./docker-deploy.sh dev-logs

# 停止开发环境
./docker-deploy.sh dev-stop
```

### 开发环境特性
- 热重载支持
- 调试模式
- 端口映射：5001 (API), 3307 (MySQL), 6380 (Redis)
- 代码卷挂载，实时同步

### 开发工作流
```bash
# 1. 启动开发环境
./docker-deploy.sh dev

# 2. 进入容器进行开发
./docker-deploy.sh shell

# 3. 运行测试
./docker-deploy.sh test

# 4. 查看日志
./docker-deploy.sh dev-logs
```

## 🏭 生产环境

### 生产环境部署
```bash
# 1. 构建生产镜像
./docker-deploy.sh build

# 2. 启动生产服务
./docker-deploy.sh start

# 3. 初始化数据库
./docker-deploy.sh init-db

# 4. 配置 Nginx（可选）
# 编辑 nginx.conf 并启动 Nginx 服务
```

### 生产环境优化

#### 1. 使用 Nginx 反向代理
```bash
# 启动包含 Nginx 的完整服务
docker-compose --profile production up -d
```

#### 2. 配置 SSL 证书
```bash
# 创建 SSL 目录
mkdir -p ssl

# 放置证书文件
cp your-cert.pem ssl/cert.pem
cp your-key.pem ssl/key.pem
```

#### 3. 性能优化
- 调整 Gunicorn 工作进程数
- 配置 Redis 缓存
- 启用 Gzip 压缩
- 设置适当的超时时间

### 生产环境监控

#### 健康检查
```bash
# 检查服务健康状态
curl http://localhost:5000/api

# 查看容器状态
docker-compose ps
```

#### 日志监控
```bash
# 查看应用日志
./docker-deploy.sh logs

# 查看特定服务日志
docker-compose logs -f mopian-backend
```

## 📊 监控和维护

### 日常维护命令

```bash
# 查看服务状态
./docker-deploy.sh status

# 重启服务
./docker-deploy.sh restart

# 更新镜像
docker-compose pull
./docker-deploy.sh restart

# 备份数据库
docker-compose exec mysql mysqldump -u root -p mopian > backup.sql

# 清理资源
./docker-deploy.sh clean
```

### 性能监控

#### 资源使用情况
```bash
# 查看容器资源使用
docker stats

# 查看磁盘使用
docker system df
```

#### 应用性能
```bash
# 查看 API 响应时间
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:5000/api

# 查看数据库连接
docker-compose exec mysql mysql -u root -p -e "SHOW PROCESSLIST;"
```

### 日志管理

#### 日志轮转
```bash
# 创建日志轮转配置
sudo tee /etc/logrotate.d/mopian << EOF
/app/logs/*.log {
    daily
    missingok
    rotate 7
    compress
    delaycompress
    notifempty
    create 644 mopian mopian
}
EOF
```

#### 日志分析
```bash
# 查看错误日志
docker-compose logs mopian-backend | grep ERROR

# 查看访问统计
docker-compose logs mopian-backend | grep "GET /api" | wc -l
```

## 🔧 故障排除

### 常见问题

#### 1. 容器启动失败
```bash
# 查看详细错误信息
docker-compose logs mopian-backend

# 检查端口占用
netstat -tulpn | grep :5000

# 检查磁盘空间
df -h
```

#### 2. 数据库连接失败
```bash
# 检查 MySQL 状态
docker-compose exec mysql mysqladmin ping

# 检查数据库配置
docker-compose exec mopian-backend env | grep DATABASE
```

#### 3. Redis 连接失败
```bash
# 检查 Redis 状态
docker-compose exec redis redis-cli ping

# 检查 Redis 配置
docker-compose exec mopian-backend env | grep REDIS
```

#### 4. API 响应慢
```bash
# 检查数据库性能
docker-compose exec mysql mysql -u root -p -e "SHOW PROCESSLIST;"

# 检查 Redis 性能
docker-compose exec redis redis-cli info memory

# 检查应用日志
docker-compose logs mopian-backend | grep "slow"
```

### 调试技巧

#### 1. 进入容器调试
```bash
# 进入后端容器
./docker-deploy.sh shell

# 进入数据库容器
docker-compose exec mysql mysql -u root -p

# 进入 Redis 容器
docker-compose exec redis redis-cli
```

#### 2. 查看实时日志
```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f mopian-backend
```

#### 3. 性能分析
```bash
# 查看容器资源使用
docker stats --no-stream

# 查看网络连接
docker-compose exec mopian-backend netstat -tulpn
```

## 📚 参考资源

### 官方文档
- [Docker 官方文档](https://docs.docker.com/)
- [Docker Compose 文档](https://docs.docker.com/compose/)
- [Flask 部署指南](https://flask.palletsprojects.com/en/2.3.x/deploying/)
- [Gunicorn 配置](https://docs.gunicorn.org/en/stable/configure.html)

### 相关工具
- [Docker Desktop](https://www.docker.com/products/docker-desktop)
- [Portainer](https://www.portainer.io/) - Docker 管理界面
- [Grafana](https://grafana.com/) - 监控仪表板
- [Prometheus](https://prometheus.io/) - 监控系统

---

**《默片》项目组**  
*一部只属于你的无声电影，正在拍摄*
