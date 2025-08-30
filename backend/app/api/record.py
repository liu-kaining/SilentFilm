from flask import Blueprint, request, jsonify, current_app
from app import db
from app.models import User, DailyRecord, FrameTransaction, Like
from app.utils import generate_record_id, generate_transaction_id, calculate_frame_cost
from app.utils.date_utils import get_today
from datetime import datetime, timedelta
import traceback

record_bp = Blueprint('record', __name__)

@record_bp.route('/timeline', methods=['GET'])
def get_timeline():
    """获取主时间轴"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({'code': 1001, 'msg': '缺少用户ID'}), 400
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'code': 1003, 'msg': '用户不存在'}), 404
        
        today = get_today()
        start_date = today.replace(day=1)
        end_date = today.replace(day=28) + timedelta(days=4)
        end_date = end_date.replace(day=1) - timedelta(days=1)
        
        records = DailyRecord.query.filter(
            DailyRecord.user_id == user_id,
            DailyRecord.date >= start_date,
            DailyRecord.date <= end_date
        ).all()
        
        timeline = []
        current_date = start_date
        
        while current_date <= end_date:
            record = next((r for r in records if r.date == current_date), None)
            
            if current_date < today:
                status = 'recorded' if record else 'past_unrecorded'
            elif current_date == today:
                status = 'recorded' if record else 'not_recorded'
            else:
                status = 'future'
            
            timeline_item = {
                'date': current_date.strftime('%Y-%m-%d'),
                'status': status,
                'text_preview': record.text[:10] + '...' if record and record.text and len(record.text) > 10 else (record.text if record else None),
                'image_preview': record.image_url if record else None
            }
            timeline.append(timeline_item)
            current_date += timedelta(days=1)
        
        today_record = DailyRecord.query.filter_by(user_id=user_id, date=today).first()
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'current_date': today.strftime('%Y-%m-%d'),
                'hundredth_birthday': user.hundredth_birthday.strftime('%Y-%m-%d'),
                'lived_frames': user.lived_frames,
                'current_frames': user.current_frames,
                'today_recorded': today_record is not None,
                'timeline': timeline
            }
        })
        
    except Exception as e:
        current_app.logger.error(f"获取时间轴失败: {str(e)}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500

@record_bp.route('/record', methods=['POST'])
def submit_record():
    """提交每日记录"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'code': 1001, 'msg': '缺少请求参数'}), 400
        
        user_id = data.get('user_id')
        date_str = data.get('date')
        text = data.get('text')
        image_url = data.get('image_url')
        
        if not user_id or not date_str:
            return jsonify({'code': 1001, 'msg': '缺少必要参数'}), 400
        
        user = User.query.get(user_id)
        if not user:
            return jsonify({'code': 1003, 'msg': '用户不存在'}), 404
        
        try:
            record_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'code': 1002, 'msg': '日期格式错误'}), 400
        
        today = get_today()
        if record_date != today:
            return jsonify({'code': 1004, 'msg': '只能提交今天的记录'}), 400
        
        if not text and not image_url:
            return jsonify({'code': 1005, 'msg': '文字和图片至少填一项'}), 400
        
        if text and len(text) > 200:
            return jsonify({'code': 1006, 'msg': '文字内容不能超过200字'}), 400
        
        existing_record = DailyRecord.query.filter_by(user_id=user_id, date=record_date).first()
        if existing_record:
            return jsonify({'code': 1007, 'msg': '今日已提交记录'}), 400
        
        record = DailyRecord(
            record_id=generate_record_id(),
            user_id=user_id,
            date=record_date,
            text=text,
            image_url=image_url,
            is_private=False,
            frame_cost=0
        )
        
        db.session.add(record)
        db.session.commit()
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'record_id': record.record_id,
                'frame_balance': user.current_frames
            }
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"提交记录失败: {str(e)}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500
