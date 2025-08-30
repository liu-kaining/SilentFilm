from flask import Blueprint, request, jsonify, current_app
from app import db
from app.models import User, DailyRecord, FrameTransaction, Like
from app.utils.date_utils import get_today
from datetime import datetime, timedelta
from sqlalchemy import func
import traceback

archive_bp = Blueprint('archive', __name__)

@archive_bp.route('/archive', methods=['GET'])
def get_archive():
    """获取档案室数据 - 严格按照文档设计
    
    参数：
    - user_id: 用户ID
    
    响应：
    - frame_balance: 当前帧数余额
    - total_records: 已录入总帧数
    - streak_days: 当前连续记录天数
    - top_liked_records: 被播放次数最多的记录
    - system_letters: 已接收的系统信
    """
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'code': 1001, 'msg': '缺少用户ID'}), 400
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'code': 1003, 'msg': '用户不存在'}), 404
        
        # 获取总记录数
        total_records = DailyRecord.query.filter_by(user_id=user_id).count()
        
        # 计算连续记录天数
        streak_days = calculate_streak_days(user_id)
        
        # 获取被点赞最多的记录（前3条）
        top_liked_records = get_top_liked_records(user_id, limit=3)
        
        # 获取系统信（这里简化处理，实际可能需要单独的表）
        system_letters = get_system_letters(user_id)
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'frame_balance': user.current_frames,
                'total_records': total_records,
                'streak_days': streak_days,
                'top_liked_records': top_liked_records,
                'system_letters': system_letters
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"获取档案室数据失败: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500

@archive_bp.route('/annual-report', methods=['GET'])
def get_annual_report():
    """生成年度默片（H5） - 严格按照文档设计
    
    参数：
    - user_id: 用户ID
    - year: 年份
    
    响应：
    - url: H5页面URL
    - available: 是否已生成
    """
    try:
        user_id = request.args.get('user_id')
        year = request.args.get('year')
        
        if not user_id or not year:
            return jsonify({'code': 1001, 'msg': '缺少必要参数'}), 400
        
        try:
            year = int(year)
        except ValueError:
            return jsonify({'code': 1002, 'msg': '年份格式错误'}), 400
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'code': 1003, 'msg': '用户不存在'}), 404
        
        # 检查年份是否已完成
        current_year = datetime.now().year
        if year >= current_year:
            return jsonify({'code': 1018, 'msg': '只能查看已完成的年份'}), 400
        
        # 检查该年份是否有记录
        start_date = datetime(year, 1, 1).date()
        end_date = datetime(year, 12, 31).date()
        
        records_count = DailyRecord.query.filter(
            DailyRecord.user_id == user_id,
            DailyRecord.date >= start_date,
            DailyRecord.date <= end_date
        ).count()
        
        if records_count == 0:
            return jsonify({'code': 1019, 'msg': '该年份没有记录'}), 400
        
        # 生成H5页面URL（这里简化处理，实际需要生成静态页面）
        report_url = f"https://film.mopian.life/{user_id}/{year}"
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'url': report_url,
                'available': True
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"获取年度报告失败: {str(e)}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500

@archive_bp.route('/export', methods=['GET'])
def export_data():
    """数据导出（用户请求） - 严格按照文档设计
    
    参数：
    - user_id: 用户ID
    
    响应：
    - download_url: 临时下载链接
    """
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'code': 1001, 'msg': '缺少用户ID'}), 400
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'code': 1003, 'msg': '用户不存在'}), 404
        
        # 获取用户所有记录
        records = DailyRecord.query.filter_by(user_id=user_id).order_by(DailyRecord.date).all()
        
        # 构建导出数据
        export_data = {
            'user_info': user.to_dict(),
            'records': [record.to_dict() for record in records],
            'export_time': datetime.now().isoformat()
        }
        
        # 这里简化处理，实际需要生成文件并提供下载链接
        # 可以使用云存储服务生成临时下载链接
        download_url = f"https://api.mopian.life/download/{user_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'download_url': download_url
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"数据导出失败: {str(e)}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500

def calculate_streak_days(user_id):
    """计算连续记录天数"""
    try:
        today = get_today()
        streak = 0
        current_date = today
        
        while True:
            record = DailyRecord.query.filter_by(
                user_id=user_id,
                date=current_date
            ).first()
            
            if record:
                streak += 1
                current_date -= timedelta(days=1)
            else:
                break
        
        return streak
    except Exception as e:
        current_app.logger.error(f"计算连续天数失败: {str(e)}")
        return 0

def get_top_liked_records(user_id, limit=3):
    """获取被点赞最多的记录"""
    try:
        # 使用子查询获取每个记录的点赞数
        subquery = db.session.query(
            Like.record_id,
            func.count(Like.like_id).label('like_count')
        ).group_by(Like.record_id).subquery()
        
        records = db.session.query(
            DailyRecord,
            subquery.c.like_count
        ).join(
            subquery,
            DailyRecord.record_id == subquery.c.record_id
        ).filter(
            DailyRecord.user_id == user_id
        ).order_by(
            subquery.c.like_count.desc()
        ).limit(limit).all()
        
        result = []
        for record, like_count in records:
            result.append({
                'date': record.date.strftime('%Y-%m-%d'),
                'text': record.text,
                'play_count': like_count
            })
        
        return result
    except Exception as e:
        current_app.logger.error(f"获取热门记录失败: {str(e)}")
        return []

def get_system_letters(user_id):
    """获取系统信（简化实现）"""
    try:
        # 这里简化处理，实际可能需要单独的系统信表
        # 根据用户记录情况生成系统信
        total_records = DailyRecord.query.filter_by(user_id=user_id).count()
        streak_days = calculate_streak_days(user_id)
        
        letters = []
        
        # 连续记录奖励信
        if streak_days in [21, 100, 365]:
            letters.append({
                'title': f'你已连续拍摄{streak_days}帧',
                'trigger_day': get_today().strftime('%Y-%m-%d'),
                'received_at': datetime.now().isoformat()
            })
        
        # 总记录数里程碑信
        if total_records in [100, 1000, 3650]:
            letters.append({
                'title': f'你已拍摄{total_records}帧',
                'trigger_day': get_today().strftime('%Y-%m-%d'),
                'received_at': datetime.now().isoformat()
            })
        
        return letters
    except Exception as e:
        current_app.logger.error(f"获取系统信失败: {str(e)}")
        return []
