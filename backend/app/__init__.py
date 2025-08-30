from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_migrate import Migrate
import redis
from config.config import config

# 初始化扩展
db = SQLAlchemy()
migrate = Migrate()
redis_client = None

def create_app(config_name='default'):
    """应用工厂函数"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # 初始化扩展
    db.init_app(app)
    migrate.init_app(app, db)
    CORS(app)
    
    # 初始化Redis
    global redis_client
    redis_client = redis.from_url(app.config['REDIS_URL'])
    
    # 注册蓝图
    from app.api import user_bp, record_bp, archive_bp
    from app.api.docs import docs_bp
    app.register_blueprint(user_bp, url_prefix='/api')
    app.register_blueprint(record_bp, url_prefix='/api')
    app.register_blueprint(archive_bp, url_prefix='/api')
    app.register_blueprint(docs_bp)
    
    # 注册错误处理器
    register_error_handlers(app)
    
    return app

def register_error_handlers(app):
    """注册错误处理器"""
    @app.errorhandler(400)
    def bad_request(error):
        return {'code': 400, 'msg': '请求参数错误'}, 400
    
    @app.errorhandler(404)
    def not_found(error):
        return {'code': 404, 'msg': '接口不存在'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return {'code': 500, 'msg': '服务器内部错误'}, 500
