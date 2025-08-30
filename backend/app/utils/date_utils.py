from datetime import date, datetime, timedelta
from dateutil.relativedelta import relativedelta

def get_today():
    """获取今天的日期"""
    return date.today()

def get_date_range(start_date, end_date):
    """获取日期范围内的所有日期
    
    Args:
        start_date (date): 开始日期
        end_date (date): 结束日期
        
    Returns:
        list: 日期列表
    """
    date_list = []
    current_date = start_date
    
    while current_date <= end_date:
        date_list.append(current_date)
        current_date += timedelta(days=1)
    
    return date_list

def get_month_range(year, month):
    """获取指定年月的日期范围
    
    Args:
        year (int): 年份
        month (int): 月份
        
    Returns:
        tuple: (月初日期, 月末日期)
    """
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(year, month + 1, 1) - timedelta(days=1)
    
    return start_date, end_date

def get_recent_days(days=30):
    """获取最近N天的日期列表
    
    Args:
        days (int): 天数
        
    Returns:
        list: 日期列表
    """
    end_date = get_today()
    start_date = end_date - timedelta(days=days-1)
    return get_date_range(start_date, end_date)

def calculate_age(birth_date):
    """计算年龄
    
    Args:
        birth_date (date): 出生日期
        
    Returns:
        int: 年龄
    """
    today = get_today()
    age = today.year - birth_date.year
    if today.month < birth_date.month or (today.month == birth_date.month and today.day < birth_date.day):
        age -= 1
    return age

def calculate_lived_days(birth_date):
    """计算已活天数
    
    Args:
        birth_date (date): 出生日期
        
    Returns:
        int: 已活天数
    """
    return (get_today() - birth_date).days

def get_hundredth_birthday(birth_date):
    """计算百岁生日
    
    Args:
        birth_date (date): 出生日期
        
    Returns:
        date: 百岁生日
    """
    return birth_date + relativedelta(years=100)
