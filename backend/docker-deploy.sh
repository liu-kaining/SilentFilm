#!/bin/bash

# 《默片》Docker 部署脚本
# 使用方法: ./docker-deploy.sh [build|start|stop|restart|logs|clean|dev]

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 打印带颜色的消息
print_message() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}================================${NC}"
    echo -e "${BLUE}  《默片》Docker 部署工具${NC}"
    echo -e "${BLUE}================================${NC}"
}

# 检查 Docker 是否安装
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker 未安装，请先安装 Docker"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi
}

# 检查环境变量文件
check_env() {
    if [ ! -f .env ]; then
        print_warning ".env 文件不存在，将使用默认配置"
        cp env.example .env
        print_message "已创建 .env 文件，请根据需要修改配置"
    fi
}

# 构建镜像
build() {
    print_message "开始构建 Docker 镜像..."
    docker-compose build --no-cache
    print_message "镜像构建完成"
}

# 启动服务
start() {
    print_message "启动《默片》服务..."
    docker-compose up -d
    print_message "服务启动完成"
    print_message "API 地址: http://localhost:5000"
    print_message "API 文档: http://localhost:5000/api"
    print_message "MySQL: localhost:3306"
    print_message "Redis: localhost:6379"
}

# 启动开发环境
start_dev() {
    print_message "启动《默片》开发环境..."
    docker-compose -f docker-compose.dev.yml up -d
    print_message "开发环境启动完成"
    print_message "API 地址: http://localhost:5001"
    print_message "API 文档: http://localhost:5001/api"
    print_message "MySQL: localhost:3307"
    print_message "Redis: localhost:6380"
}

# 停止服务
stop() {
    print_message "停止《默片》服务..."
    docker-compose down
    print_message "服务已停止"
}

# 停止开发环境
stop_dev() {
    print_message "停止《默片》开发环境..."
    docker-compose -f docker-compose.dev.yml down
    print_message "开发环境已停止"
}

# 重启服务
restart() {
    print_message "重启《默片》服务..."
    docker-compose restart
    print_message "服务重启完成"
}

# 查看日志
logs() {
    print_message "查看服务日志..."
    docker-compose logs -f
}

# 查看开发环境日志
logs_dev() {
    print_message "查看开发环境日志..."
    docker-compose -f docker-compose.dev.yml logs -f
}

# 清理资源
clean() {
    print_warning "这将删除所有容器、镜像和数据卷，确定继续吗？(y/N)"
    read -r response
    if [[ "$response" =~ ^([yY][eE][sS]|[yY])$ ]]; then
        print_message "清理 Docker 资源..."
        docker-compose down -v --rmi all
        docker system prune -f
        print_message "清理完成"
    else
        print_message "取消清理操作"
    fi
}

# 初始化数据库
init_db() {
    print_message "初始化数据库..."
    docker-compose exec mopian-backend python run.py init-db
    print_message "数据库初始化完成"
}

# 运行测试
test() {
    print_message "运行测试..."
    docker-compose exec mopian-backend python -m pytest
    print_message "测试完成"
}

# 进入容器
shell() {
    print_message "进入后端容器..."
    docker-compose exec mopian-backend /bin/bash
}

# 显示状态
status() {
    print_message "服务状态:"
    docker-compose ps
    echo ""
    print_message "资源使用情况:"
    docker stats --no-stream
}

# 显示帮助
show_help() {
    echo "使用方法: $0 [命令]"
    echo ""
    echo "命令:"
    echo "  build     构建 Docker 镜像"
    echo "  start     启动生产环境服务"
    echo "  stop      停止生产环境服务"
    echo "  restart   重启生产环境服务"
    echo "  logs      查看生产环境日志"
    echo "  dev       启动开发环境服务"
    echo "  dev-stop  停止开发环境服务"
    echo "  dev-logs  查看开发环境日志"
    echo "  init-db   初始化数据库"
    echo "  test      运行测试"
    echo "  shell     进入后端容器"
    echo "  status    显示服务状态"
    echo "  clean     清理所有 Docker 资源"
    echo "  help      显示此帮助信息"
}

# 主函数
main() {
    print_header
    
    # 检查 Docker
    check_docker
    
    # 检查环境变量
    check_env
    
    case "$1" in
        build)
            build
            ;;
        start)
            start
            ;;
        stop)
            stop
            ;;
        restart)
            restart
            ;;
        logs)
            logs
            ;;
        dev)
            start_dev
            ;;
        dev-stop)
            stop_dev
            ;;
        dev-logs)
            logs_dev
            ;;
        init-db)
            init_db
            ;;
        test)
            test
            ;;
        shell)
            shell
            ;;
        status)
            status
            ;;
        clean)
            clean
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "未知命令: $1"
            echo ""
            show_help
            exit 1
            ;;
    esac
}

# 执行主函数
main "$@"
