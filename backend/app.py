import os
from dotenv import load_dotenv
from app import create_app, db

# 加载环境变量
load_dotenv()

# 创建应用实例
app = create_app(os.getenv('FLASK_ENV', 'development'))

@app.shell_context_processor
def make_shell_context():
    """为Flask shell提供上下文"""
    return {
        'db': db,
        'app': app
    }

@app.cli.command()
def init_db():
    """初始化数据库"""
    db.create_all()
    print('数据库表已创建')

@app.cli.command()
def drop_db():
    """删除数据库表"""
    db.drop_all()
    print('数据库表已删除')

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
