import os
from datetime import datetime

class Config:
    """基础配置类"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    # 使用SQLite数据库，方便测试
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///silentfilm.db'
    
    # Redis配置（可选）
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379/0'
    
    # 微信小程序配置
    WECHAT_APP_ID = os.environ.get('WECHAT_APP_ID') or 'test_app_id'
    WECHAT_APP_SECRET = os.environ.get('WECHAT_APP_SECRET') or 'test_app_secret'
    
    # 腾讯云COS配置（可选）
    COS_SECRET_ID = os.environ.get('COS_SECRET_ID') or 'test_secret_id'
    COS_SECRET_KEY = os.environ.get('COS_SECRET_KEY') or 'test_secret_key'
    COS_BUCKET = os.environ.get('COS_BUCKET') or 'silentfilm-test'
    COS_REGION = os.environ.get('COS_REGION') or 'ap-beijing'
    
    # 帧系统配置
    INITIAL_FRAMES = 10000  # 初始帧数
    MIN_FRAME_COST = 10     # 最小帧数消耗
    MAX_FRAME_COST = 100    # 最大帧数消耗
    STREAK_REWARD = 50      # 连续记录奖励

class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    REDIS_URL = os.environ.get('REDIS_URL')
    WECHAT_APP_ID = os.environ.get('WECHAT_APP_ID')
    WECHAT_APP_SECRET = os.environ.get('WECHAT_APP_SECRET')
    COS_SECRET_ID = os.environ.get('COS_SECRET_ID')
    COS_SECRET_KEY = os.environ.get('COS_SECRET_KEY')
    COS_BUCKET = os.environ.get('COS_BUCKET')
    COS_REGION = os.environ.get('COS_REGION')

# 配置映射
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
