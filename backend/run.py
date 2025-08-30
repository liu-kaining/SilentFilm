#!/usr/bin/env python3
"""
《默片》后端服务启动脚本
"""

import os
import sys
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db

def main():
    """主函数"""
    # 获取环境配置
    env = os.getenv('FLASK_ENV', 'development')
    
    # 创建应用
    app = create_app(env)
    
    # 检查是否需要初始化数据库
    if len(sys.argv) > 1 and sys.argv[1] == 'init-db':
        with app.app_context():
            db.create_all()
            print("✅ 数据库表已创建")
            return
    
    # 检查是否需要删除数据库
    if len(sys.argv) > 1 and sys.argv[1] == 'drop-db':
        with app.app_context():
            db.drop_all()
            print("🗑️ 数据库表已删除")
            return
    
    # 获取端口号
    port = 5000
    if len(sys.argv) > 1 and sys.argv[1].isdigit():
        port = int(sys.argv[1])
    elif len(sys.argv) > 2 and sys.argv[2].isdigit():
        port = int(sys.argv[2])
    
    # 启动应用
    print(f"🚀 启动《默片》后端服务 (环境: {env})")
    print(f"📡 API地址: http://localhost:{port}")
    print(f"📚 API文档: http://localhost:{port}/api")
    print("按 Ctrl+C 停止服务")
    
    app.run(
        debug=env == 'development',
        host='0.0.0.0',
        port=port
    )

if __name__ == '__main__':
    main()
