from app import db
from datetime import datetime

class Like(db.Model):
    """点赞表 - 严格按照文档设计"""
    __tablename__ = 'likes'
    
    like_id = db.Column(db.String(20), primary_key=True, comment='点赞ID (l-xxx)')
    user_id = db.Column(db.String(20), db.ForeignKey('users.user_id'), nullable=False, comment='点赞者用户ID')
    record_id = db.Column(db.String(20), db.ForeignKey('daily_records.record_id'), nullable=False, comment='被点赞的记录ID')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='创建时间')
    
    # 唯一约束：同一用户对同一记录只能点赞一次
    __table_args__ = (
        db.UniqueConstraint('user_id', 'record_id', name='uk_user_record'),
        db.Index('idx_record_likes', 'record_id'),
        db.Index('idx_user_likes', 'user_id', 'created_at')
    )
    
    def to_dict(self):
        """转换为字典"""
        return {
            'like_id': self.like_id,
            'user_id': self.user_id,
            'record_id': self.record_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Like {self.like_id} - User:{self.user_id} Record:{self.record_id}>'
