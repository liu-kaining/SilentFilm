import math
from datetime import date
from flask import current_app

def calculate_frame_cost(target_date):
    """计算补签/修改记录消耗的帧数
    
    严格按照文档中的算法：
    consumed_frames = min(100, max(10, floor(sqrt(days_diff) * 5)))
    
    Args:
        target_date (date): 目标日期
        
    Returns:
        int: 消耗的帧数
    """
    today = date.today()
    days_diff = (today - target_date).days
    
    # 不能操作未来日期
    if days_diff < 0:
        raise ValueError("不能操作未来日期")
    
    # 计算消耗帧数
    cost = math.floor(math.sqrt(days_diff) * 5)
    
    # 限制在最小值和最大值之间
    min_cost = current_app.config.get('MIN_FRAME_COST', 10)
    max_cost = current_app.config.get('MAX_FRAME_COST', 100)
    
    return min(max_cost, max(min_cost, cost))

def calculate_like_frame_cost():
    """计算点赞消耗的帧数"""
    return current_app.config.get('LIKE_FRAME_COST', 1)

def calculate_streak_reward(streak_days):
    """计算连续记录奖励帧数
    
    Args:
        streak_days (int): 连续记录天数
        
    Returns:
        int: 奖励帧数，如果没有奖励返回0
    """
    rewards = current_app.config.get('STREAK_REWARDS', [21, 100, 365])
    
    if streak_days in rewards:
        return streak_days
    return 0
