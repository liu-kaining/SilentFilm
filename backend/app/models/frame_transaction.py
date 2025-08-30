from app import db
from datetime import datetime, date

class FrameTransaction(db.Model):
    """帧交易记录表 - 严格按照文档设计"""
    __tablename__ = 'frame_transactions'
    
    tx_id = db.Column(db.String(20), primary_key=True, comment='交易ID (t-xxx)')
    user_id = db.Column(db.String(20), db.ForeignKey('users.user_id'), nullable=False, comment='用户ID')
    type = db.Column(db.String(20), nullable=False, comment='交易类型：initial, reward, consume_edit, consume_resent, consume_like')
    amount = db.Column(db.Integer, nullable=False, comment='正数为增加，负数为消耗')
    target_date = db.Column(db.Date, nullable=True, comment='操作的目标日期（如补签哪天）')
    reason = db.Column(db.String(100), nullable=True, comment='说明，如"连续30天奖励"')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow, comment='创建时间')
    
    # 索引
    __table_args__ = (
        db.Index('idx_user_created', 'user_id', 'created_at'),
        db.Index('idx_type', 'type')
    )
    
    # 交易类型常量
    TYPE_INITIAL = 'initial'           # 初始帧数
    TYPE_REWARD = 'reward'             # 奖励帧数
    TYPE_CONSUME_EDIT = 'consume_edit'     # 消耗帧数-修改
    TYPE_CONSUME_RESENT = 'consume_resent' # 消耗帧数-补签
    TYPE_CONSUME_LIKE = 'consume_like'     # 消耗帧数-点赞
    
    @classmethod
    def get_valid_types(cls):
        """获取有效的交易类型"""
        return [
            cls.TYPE_INITIAL,
            cls.TYPE_REWARD,
            cls.TYPE_CONSUME_EDIT,
            cls.TYPE_CONSUME_RESENT,
            cls.TYPE_CONSUME_LIKE
        ]
    
    def __init__(self, **kwargs):
        super(FrameTransaction, self).__init__(**kwargs)
        # 验证交易类型
        if self.type not in self.get_valid_types():
            raise ValueError(f"无效的交易类型: {self.type}")
    
    def to_dict(self):
        """转换为字典"""
        return {
            'tx_id': self.tx_id,
            'user_id': self.user_id,
            'type': self.type,
            'amount': self.amount,
            'target_date': self.target_date.strftime('%Y-%m-%d') if self.target_date else None,
            'reason': self.reason,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def is_consumption(self):
        """是否为消耗类交易"""
        return self.type.startswith('consume_')
    
    def is_reward(self):
        """是否为奖励类交易"""
        return self.type == self.TYPE_REWARD
    
    def is_initial(self):
        """是否为初始帧数"""
        return self.type == self.TYPE_INITIAL
    
    def get_type_display(self):
        """获取交易类型显示名称"""
        type_map = {
            self.TYPE_INITIAL: '初始帧数',
            self.TYPE_REWARD: '奖励帧数',
            self.TYPE_CONSUME_EDIT: '修改记录',
            self.TYPE_CONSUME_RESENT: '补签记录',
            self.TYPE_CONSUME_LIKE: '点赞他人'
        }
        return type_map.get(self.type, self.type)
    
    def __repr__(self):
        return f'<FrameTransaction {self.tx_id} - {self.type} {self.amount}>'
