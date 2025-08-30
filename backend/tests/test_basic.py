import pytest
from app import create_app, db
from app.models import User, DailyRecord, FrameTransaction, Like

@pytest.fixture
def app():
    """创建测试应用"""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

@pytest.fixture
def client(app):
    """创建测试客户端"""
    return app.test_client()

def test_app_creation(app):
    """测试应用创建"""
    assert app is not None
    assert app.config['TESTING'] is True

def test_database_creation(app):
    """测试数据库表创建"""
    with app.app_context():
        # 检查表是否存在
        tables = db.engine.table_names()
        assert 'users' in tables
        assert 'daily_records' in tables
        assert 'frame_transactions' in tables
        assert 'likes' in tables

def test_user_model(app):
    """测试用户模型"""
    with app.app_context():
        from datetime import date
        
        user = User(
            user_id='u-test123',
            wx_openid='test_openid',
            birth_date=date(1990, 5, 12),
            lived_frames=10000,
            current_frames=10000
        )
        
        db.session.add(user)
        db.session.commit()
        
        # 验证用户创建
        saved_user = User.query.get('u-test123')
        assert saved_user is not None
        assert saved_user.wx_openid == 'test_openid'
        assert saved_user.lived_frames == 10000
