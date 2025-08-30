# 《默片》Docker 操作 Makefile

.PHONY: help build start stop restart logs dev dev-stop clean status test shell init-db

# 默认目标
help:
	@echo "《默片》Docker 操作命令"
	@echo ""
	@echo "生产环境:"
	@echo "  make build      - 构建 Docker 镜像"
	@echo "  make start      - 启动生产环境服务"
	@echo "  make stop       - 停止生产环境服务"
	@echo "  make restart    - 重启生产环境服务"
	@echo "  make logs       - 查看生产环境日志"
	@echo "  make status     - 查看服务状态"
	@echo ""
	@echo "开发环境:"
	@echo "  make dev        - 启动开发环境服务"
	@echo "  make dev-stop   - 停止开发环境服务"
	@echo "  make dev-logs   - 查看开发环境日志"
	@echo ""
	@echo "维护操作:"
	@echo "  make init-db    - 初始化数据库"
	@echo "  make test       - 运行测试"
	@echo "  make shell      - 进入后端容器"
	@echo "  make clean      - 清理所有 Docker 资源"
	@echo "  make help       - 显示此帮助信息"

# 生产环境操作
build:
	@echo "构建 Docker 镜像..."
	docker-compose build --no-cache

start:
	@echo "启动生产环境服务..."
	docker-compose up -d
	@echo "服务启动完成"
	@echo "API 地址: http://localhost:5000"
	@echo "API 文档: http://localhost:5000/api"

stop:
	@echo "停止生产环境服务..."
	docker-compose down

restart:
	@echo "重启生产环境服务..."
	docker-compose restart

logs:
	@echo "查看生产环境日志..."
	docker-compose logs -f

status:
	@echo "服务状态:"
	docker-compose ps
	@echo ""
	@echo "资源使用情况:"
	docker stats --no-stream

# 开发环境操作
dev:
	@echo "启动开发环境服务..."
	docker-compose -f docker-compose.dev.yml up -d
	@echo "开发环境启动完成"
	@echo "API 地址: http://localhost:5001"
	@echo "API 文档: http://localhost:5001/api"

dev-stop:
	@echo "停止开发环境服务..."
	docker-compose -f docker-compose.dev.yml down

dev-logs:
	@echo "查看开发环境日志..."
	docker-compose -f docker-compose.dev.yml logs -f

# 维护操作
init-db:
	@echo "初始化数据库..."
	docker-compose exec mopian-backend python run.py init-db
	@echo "数据库初始化完成"

test:
	@echo "运行测试..."
	docker-compose exec mopian-backend python -m pytest

shell:
	@echo "进入后端容器..."
	docker-compose exec mopian-backend /bin/bash

clean:
	@echo "清理 Docker 资源..."
	docker-compose down -v --rmi all
	docker system prune -f
	@echo "清理完成"

# 生产环境（包含 Nginx）
prod:
	@echo "启动生产环境（包含 Nginx）..."
	docker-compose --profile production up -d
	@echo "生产环境启动完成"
	@echo "HTTP 地址: http://localhost"
	@echo "HTTPS 地址: https://localhost"

# 备份数据库
backup:
	@echo "备份数据库..."
	docker-compose exec mysql mysqldump -u root -pmopian_root_password mopian > backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "数据库备份完成"

# 恢复数据库
restore:
	@echo "恢复数据库..."
	@read -p "请输入备份文件名: " backup_file; \
	docker-compose exec -T mysql mysql -u root -pmopian_root_password mopian < $$backup_file
	@echo "数据库恢复完成"

# 更新服务
update:
	@echo "更新服务..."
	docker-compose pull
	docker-compose up -d
	@echo "服务更新完成"

# 查看资源使用
resources:
	@echo "容器资源使用情况:"
	docker stats --no-stream
	@echo ""
	@echo "磁盘使用情况:"
	docker system df

# 健康检查
health:
	@echo "健康检查..."
	@curl -f http://localhost:5000/api || echo "API 服务不可用"
	@docker-compose exec mysql mysqladmin ping -h localhost || echo "MySQL 不可用"
	@docker-compose exec redis redis-cli ping || echo "Redis 不可用"
