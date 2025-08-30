import uuid
import time
import random
import string

def generate_id(prefix=''):
    """生成唯一ID
    
    Args:
        prefix (str): ID前缀，如 'u' for user, 'r' for record, 't' for transaction, 'l' for like
    
    Returns:
        str: 格式如 'u-12345678' 或 'r-abcdef12'
    """
    # 生成8位随机字符串
    random_str = ''.join(random.choices(string.ascii_lowercase + string.digits, k=8))
    
    if prefix:
        return f"{prefix}-{random_str}"
    else:
        return random_str

def generate_user_id():
    """生成用户ID"""
    return generate_id('u')

def generate_record_id():
    """生成记录ID"""
    return generate_id('r')

def generate_transaction_id():
    """生成交易ID"""
    return generate_id('t')

def generate_like_id():
    """生成点赞ID"""
    return generate_id('l')
