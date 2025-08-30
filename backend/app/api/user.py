from flask import Blueprint, request, jsonify, current_app
from app import db
from app.models import User, FrameTransaction
from app.utils import generate_user_id, generate_transaction_id, verify_wx_login
from app.utils.date_utils import calculate_lived_days, get_hundredth_birthday
from datetime import datetime
import traceback

user_bp = Blueprint('user', __name__)

@user_bp.route('/init-user', methods=['POST'])
def init_user():
    """用户初始化 - 严格按照文档设计
    
    请求参数：
    - wx_openid: 微信 OpenID
    - birth_date: 出生日期 (YYYY-MM-DD)
    
    响应：
    - user_id: 系统生成的用户ID
    - hundredth_birthday: 百岁生日
    - lived_frames: 已活天数，即初始帧数
    - current_frames: 当前可用帧数
    """
    try:
        data = request.get_json()
        
        # 参数验证
        if not data:
            return jsonify({'code': 1001, 'msg': '缺少请求参数'}), 400
        
        wx_openid = data.get('wx_openid')
        birth_date_str = data.get('birth_date')
        
        if not wx_openid or not birth_date_str:
            return jsonify({'code': 1001, 'msg': '缺少必要参数'}), 400
        
        # 解析出生日期
        try:
            birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'code': 1002, 'msg': '出生日期格式错误'}), 400
        
        # 检查用户是否已存在
        existing_user = User.query.filter_by(wx_openid=wx_openid).first()
        if existing_user:
            return jsonify({
                'code': 0,
                'msg': 'success',
                'data': existing_user.to_dict()
            })
        
        # 计算百岁生日和已活天数
        hundredth_birthday = get_hundredth_birthday(birth_date)
        lived_frames = calculate_lived_days(birth_date)
        
        # 创建用户
        user = User(
            user_id=generate_user_id(),
            wx_openid=wx_openid,
            birth_date=birth_date,
            hundredth_birthday=hundredth_birthday,
            lived_frames=lived_frames,
            current_frames=lived_frames
        )
        
        # 创建初始帧交易记录
        transaction = FrameTransaction(
            tx_id=generate_transaction_id(),
            user_id=user.user_id,
            type=FrameTransaction.TYPE_INITIAL,
            amount=lived_frames,
            reason='注册时获得已活天数帧数'
        )
        
        # 保存到数据库
        db.session.add(user)
        db.session.add(transaction)
        db.session.commit()
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': {
                'user_id': user.user_id,
                'hundredth_birthday': user.hundredth_birthday.strftime('%Y-%m-%d'),
                'lived_frames': user.lived_frames,
                'current_frames': user.current_frames
            }
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"用户初始化失败: {str(e)}")
        current_app.logger.error(traceback.format_exc())
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500

@user_bp.route('/user/<user_id>', methods=['GET'])
def get_user(user_id):
    """获取用户信息"""
    try:
        user = User.query.get(user_id)
        if not user:
            return jsonify({'code': 1003, 'msg': '用户不存在'}), 404
        
        return jsonify({
            'code': 0,
            'msg': 'success',
            'data': user.to_dict()
        })
        
    except Exception as e:
        current_app.logger.error(f"获取用户信息失败: {str(e)}")
        return jsonify({'code': 500, 'msg': '服务器内部错误'}), 500
