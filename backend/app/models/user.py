from app import db
from datetime import datetime, date
from dateutil.relativedelta import relativedelta

class User(db.Model):
    """用户表 - 严格按照文档设计"""
    __tablename__ = 'users'
    
    user_id = db.Column(db.String(20), primary_key=True, comment='系统生成的用户ID (u-xxx)')
    wx_openid = db.Column(db.String(50), unique=True, nullable=False, comment='微信 OpenID，唯一标识')
    birth_date = db.Column(db.Date, nullable=False, comment='出生日期')
    hundredth_birthday = db.Column(db.Date, nullable=False, comment='百岁生日，用于计算总帧数')
    lived_frames = db.Column(db.Integer, nullable=False, comment='注册时已活天数，即初始帧数')
    current_frames = db.Column(db.Integer, nullable=False, default=0, comment='当前可用帧数（可消耗）')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='注册时间')
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow, comment='最后更新时间')
    
    # 关系
    daily_records = db.relationship('DailyRecord', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    frame_transactions = db.relationship('FrameTransaction', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    likes_given = db.relationship('Like', backref='liker', lazy='dynamic', foreign_keys='Like.user_id')
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if self.birth_date and not self.hundredth_birthday:
            self.hundredth_birthday = self.birth_date + relativedelta(years=100)
        if self.birth_date and not self.lived_frames:
            self.lived_frames = (date.today() - self.birth_date).days
    
    def to_dict(self):
        """转换为字典"""
        return {
            'user_id': self.user_id,
            'wx_openid': self.wx_openid,
            'birth_date': self.birth_date.strftime('%Y-%m-%d') if self.birth_date else None,
            'hundredth_birthday': self.hundredth_birthday.strftime('%Y-%m-%d') if self.hundredth_birthday else None,
            'lived_frames': self.lived_frames,
            'current_frames': self.current_frames,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def get_remaining_frames(self):
        """获取剩余帧数（百岁生日 - 今天）"""
        if self.hundredth_birthday:
            return max(0, (self.hundredth_birthday - date.today()).days)
        return 0
    
    def can_consume_frames(self, amount):
        """检查是否可以消耗指定数量的帧"""
        return self.current_frames >= amount
    
    def consume_frames(self, amount, reason, target_date=None):
        """消耗帧数"""
        if not self.can_consume_frames(amount):
            raise ValueError(f"帧数不足，当前{self.current_frames}，需要{amount}")
        
        self.current_frames -= amount
        
        # 创建交易记录
        from app.models.frame_transaction import FrameTransaction
        transaction = FrameTransaction(
            user_id=self.user_id,
            type='consume',
            amount=-amount,
            target_date=target_date,
            reason=reason
        )
        
        return transaction
    
    def add_frames(self, amount, reason, target_date=None):
        """增加帧数"""
        self.current_frames += amount
        
        # 创建交易记录
        from app.models.frame_transaction import FrameTransaction
        transaction = FrameTransaction(
            user_id=self.user_id,
            type='reward',
            amount=amount,
            target_date=target_date,
            reason=reason
        )
        
        return transaction
    
    def __repr__(self):
        return f'<User {self.user_id}>'
