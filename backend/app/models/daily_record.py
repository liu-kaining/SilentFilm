from app import db
from datetime import datetime, date

class DailyRecord(db.Model):
    """每日记录表 - 严格按照文档设计"""
    __tablename__ = 'daily_records'
    
    record_id = db.Column(db.String(20), primary_key=True, comment='记录ID (r-xxx)')
    user_id = db.Column(db.String(20), db.ForeignKey('users.user_id'), nullable=False, comment='用户ID')
    date = db.Column(db.Date, nullable=False, comment='记录日期（年-月-日）')
    text = db.Column(db.String(200), nullable=True, comment='文字内容，≤200字')
    image_url = db.Column(db.String(500), nullable=True, comment='图片CDN地址')
    is_private = db.Column(db.Boolean, nullable=False, default=False, comment='是否私密：0=公开，1=私密（7天后自动转公开）')
    frame_cost = db.Column(db.Integer, nullable=False, default=0, comment='补签/修改时消耗的帧数，正常提交为0')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='提交时间')
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    likes = db.relationship('Like', backref='record', lazy='dynamic', cascade='all, delete-orphan')
    
    # 唯一约束：每个用户每天只能有一条记录
    __table_args__ = (
        db.UniqueConstraint('user_id', 'date', name='uk_user_date'),
        db.Index('idx_user_created', 'user_id', 'created_at'),
        db.Index('idx_user_date', 'user_id', 'date'),
        db.Index('idx_date', 'date')
    )
    
    def __init__(self, **kwargs):
        super(DailyRecord, self).__init__(**kwargs)
        # 验证文字长度
        if self.text and len(self.text) > 200:
            raise ValueError("文字内容不能超过200字")
    
    def to_dict(self):
        """转换为字典"""
        return {
            'record_id': self.record_id,
            'user_id': self.user_id,
            'date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'text': self.text,
            'image_url': self.image_url,
            'is_private': self.is_private,
            'frame_cost': self.frame_cost,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'like_count': self.likes.count()
        }
    
    def to_timeline_dict(self):
        """转换为时间轴显示格式"""
        return {
            'date': self.date.strftime('%Y-%m-%d') if self.date else None,
            'status': 'recorded',
            'text_preview': self.text[:10] + '...' if self.text and len(self.text) > 10 else self.text,
            'image_preview': self.image_url
        }
    
    def is_public(self):
        """检查记录是否已公开（超过7天私密期）"""
        if not self.is_private:
            return True
        return (date.today() - self.date).days > 7
    
    def can_be_liked(self):
        """检查记录是否可以被点赞"""
        return self.is_public()
    
    def get_like_count(self):
        """获取点赞数量"""
        return self.likes.count()
    
    def __repr__(self):
        return f'<DailyRecord {self.record_id} - {self.date}>'
