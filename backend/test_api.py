#!/usr/bin/env python3
"""
《默片》API 测试版本
使用内存数据库，无需外部依赖
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime, date
import uuid

app = Flask(__name__)
CORS(app)

# 内存数据库
def init_db():
    """初始化内存数据库"""
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # 创建用户表
    cursor.execute('''
        CREATE TABLE users (
            user_id TEXT PRIMARY KEY,
            wx_openid TEXT UNIQUE,
            birth_date TEXT,
            hundredth_birthday TEXT,
            lived_frames INTEGER,
            current_frames INTEGER,
            created_at TEXT
        )
    ''')
    
    # 创建记录表
    cursor.execute('''
        CREATE TABLE daily_records (
            record_id TEXT PRIMARY KEY,
            user_id TEXT,
            date TEXT,
            text TEXT,
            image_url TEXT,
            is_private INTEGER DEFAULT 0,
            frame_cost INTEGER,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # 创建帧交易表
    cursor.execute('''
        CREATE TABLE frame_transactions (
            tx_id TEXT PRIMARY KEY,
            user_id TEXT,
            type TEXT,
            amount INTEGER,
            target_date TEXT,
            reason TEXT,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id)
        )
    ''')
    
    # 创建点赞表
    cursor.execute('''
        CREATE TABLE likes (
            like_id TEXT PRIMARY KEY,
            user_id TEXT,
            record_id TEXT,
            created_at TEXT,
            FOREIGN KEY (user_id) REFERENCES users (user_id),
            FOREIGN KEY (record_id) REFERENCES daily_records (record_id)
        )
    ''')
    
    conn.commit()
    return conn

# 全局数据库连接
db_conn = init_db()

def get_db():
    """获取数据库连接"""
    return db_conn

def calculate_lived_days(birth_date_str):
    """计算已活天数"""
    birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
    today = date.today()
    return (today - birth_date).days

def calculate_hundredth_birthday(birth_date_str):
    """计算百岁生日"""
    birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
    hundredth = birth_date.replace(year=birth_date.year + 100)
    return hundredth.strftime('%Y-%m-%d')

def calculate_remaining_days(birth_date_str):
    """计算剩余天数"""
    birth_date = datetime.strptime(birth_date_str, '%Y-%m-%d').date()
    hundredth = birth_date.replace(year=birth_date.year + 100)
    today = date.today()
    return (hundredth - today).days

@app.route('/api', methods=['GET'])
def api_docs():
    """API文档"""
    return jsonify({
        "name": "《默片》API (测试版)",
        "version": "1.0.0-test",
        "description": "一部只属于你的无声电影，正在拍摄",
        "base_url": "http://localhost:5001",
        "endpoints": {
            "用户相关": {
                "POST /api/init-user": "用户初始化",
                "GET /api/user/{user_id}": "获取用户信息"
            },
            "记录相关": {
                "GET /api/timeline": "获取主时间轴",
                "POST /api/record": "提交每日记录",
                "POST /api/record/override": "补签/修改/删除记录",
                "POST /api/like": "点赞（播放他人帧）"
            },
            "档案室相关": {
                "GET /api/archive": "获取档案室数据",
                "GET /api/annual-report": "生成年度默片（H5）",
                "GET /api/export": "数据导出"
            }
        },
        "note": "这是测试版本，使用内存数据库，重启后数据会丢失"
    })

@app.route('/api/init-user', methods=['POST'])
def init_user():
    """用户初始化"""
    try:
        data = request.get_json()
        wx_openid = data.get('wx_openid')
        birth_date = data.get('birth_date')
        
        if not wx_openid or not birth_date:
            return jsonify({"code": 1001, "msg": "缺少必要参数"}), 400
        
        db = get_db()
        cursor = db.cursor()
        
        # 检查用户是否已存在
        cursor.execute('SELECT * FROM users WHERE wx_openid = ?', (wx_openid,))
        existing_user = cursor.fetchone()
        
        if existing_user:
            # 返回现有用户
            user_data = {
                "user_id": existing_user[0],
                "wx_openid": existing_user[1],
                "birth_date": existing_user[2],
                "hundredth_birthday": existing_user[3],
                "lived_frames": existing_user[4],
                "current_frames": existing_user[5]
            }
            return jsonify({"code": 0, "msg": "success", "data": user_data})
        
        # 创建新用户
        user_id = f"user_{uuid.uuid4().hex[:8]}"
        lived_days = calculate_lived_days(birth_date)
        hundredth_birthday = calculate_hundredth_birthday(birth_date)
        remaining_days = calculate_remaining_days(birth_date)
        
        cursor.execute('''
            INSERT INTO users (user_id, wx_openid, birth_date, hundredth_birthday, 
                             lived_frames, current_frames, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, wx_openid, birth_date, hundredth_birthday, 
              lived_days, remaining_days, datetime.now().isoformat()))
        
        # 创建初始帧交易记录
        tx_id = f"tx_{uuid.uuid4().hex[:8]}"
        cursor.execute('''
            INSERT INTO frame_transactions (tx_id, user_id, type, amount, 
                                          target_date, reason, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (tx_id, user_id, 'initial', remaining_days, birth_date, 
              '用户初始化', datetime.now().isoformat()))
        
        db.commit()
        
        user_data = {
            "user_id": user_id,
            "wx_openid": wx_openid,
            "birth_date": birth_date,
            "hundredth_birthday": hundredth_birthday,
            "lived_frames": lived_days,
            "current_frames": remaining_days
        }
        
        return jsonify({"code": 0, "msg": "success", "data": user_data})
        
    except Exception as e:
        print(f"用户初始化失败: {e}")
        return jsonify({"code": 500, "msg": "服务器内部错误"}), 500

@app.route('/api/timeline', methods=['GET'])
def get_timeline():
    """获取时间轴"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"code": 1001, "msg": "缺少用户ID"}), 400
        
        db = get_db()
        cursor = db.cursor()
        
        # 获取用户信息
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({"code": 1002, "msg": "用户不存在"}), 404
        
        # 获取最近30天的记录
        cursor.execute('''
            SELECT date, text, image_url, frame_cost 
            FROM daily_records 
            WHERE user_id = ? 
            ORDER BY date DESC 
            LIMIT 30
        ''', (user_id,))
        records = cursor.fetchall()
        
        # 构建时间轴数据
        timeline = []
        today = date.today()
        
        for i in range(30):
            check_date = today.replace(day=today.day - i)
            date_str = check_date.strftime('%Y-%m-%d')
            
            # 查找是否有记录
            record = next((r for r in records if r[0] == date_str), None)
            
            if record:
                timeline.append({
                    "date": date_str,
                    "status": "recorded",
                    "text_preview": record[1][:20] + "..." if record[1] and len(record[1]) > 20 else record[1],
                    "image_preview": record[2],
                    "frame_cost": record[3]
                })
            elif check_date == today:
                timeline.append({
                    "date": date_str,
                    "status": "not_recorded"
                })
            else:
                timeline.append({
                    "date": date_str,
                    "status": "past"
                })
        
        # 检查今天是否已记录
        today_str = today.strftime('%Y-%m-%d')
        today_recorded = any(item['date'] == today_str and item['status'] == 'recorded' for item in timeline)
        
        return jsonify({
            "code": 0,
            "msg": "success",
            "data": {
                "timeline": timeline,
                "today_recorded": today_recorded
            }
        })
        
    except Exception as e:
        print(f"获取时间轴失败: {e}")
        return jsonify({"code": 500, "msg": "服务器内部错误"}), 500

@app.route('/api/record', methods=['POST'])
def submit_record():
    """提交记录"""
    try:
        data = request.get_json()
        user_id = data.get('user_id')
        record_date = data.get('date')
        text = data.get('text')
        image_url = data.get('image_url')
        
        if not user_id or not record_date:
            return jsonify({"code": 1001, "msg": "缺少必要参数"}), 400
        
        if not text and not image_url:
            return jsonify({"code": 1002, "msg": "文字和图片至少填一项"}), 400
        
        db = get_db()
        cursor = db.cursor()
        
        # 检查是否已有记录
        cursor.execute('SELECT * FROM daily_records WHERE user_id = ? AND date = ?', 
                      (user_id, record_date))
        existing_record = cursor.fetchone()
        
        if existing_record:
            return jsonify({"code": 1003, "msg": "该日期已有记录"}), 400
        
        # 计算帧数消耗
        frame_cost = 10  # 简化版本，固定消耗10帧
        
        # 检查用户帧数是否足够
        cursor.execute('SELECT current_frames FROM users WHERE user_id = ?', (user_id,))
        user_frames = cursor.fetchone()[0]
        
        if user_frames < frame_cost:
            return jsonify({"code": 1004, "msg": "帧数不足"}), 400
        
        # 创建记录
        record_id = f"record_{uuid.uuid4().hex[:8]}"
        cursor.execute('''
            INSERT INTO daily_records (record_id, user_id, date, text, image_url, 
                                     frame_cost, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (record_id, user_id, record_date, text, image_url, 
              frame_cost, datetime.now().isoformat()))
        
        # 扣除帧数
        cursor.execute('UPDATE users SET current_frames = current_frames - ? WHERE user_id = ?', 
                      (frame_cost, user_id))
        
        # 创建交易记录
        tx_id = f"tx_{uuid.uuid4().hex[:8]}"
        cursor.execute('''
            INSERT INTO frame_transactions (tx_id, user_id, type, amount, 
                                          target_date, reason, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (tx_id, user_id, 'consumption', -frame_cost, record_date, 
              '记录消耗', datetime.now().isoformat()))
        
        db.commit()
        
        return jsonify({
            "code": 0,
            "msg": "success",
            "data": {
                "record_id": record_id,
                "frame_cost": frame_cost
            }
        })
        
    except Exception as e:
        print(f"提交记录失败: {e}")
        return jsonify({"code": 500, "msg": "服务器内部错误"}), 500

@app.route('/api/archive', methods=['GET'])
def get_archive():
    """获取档案室数据"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"code": 1001, "msg": "缺少用户ID"}), 400
        
        db = get_db()
        cursor = db.cursor()
        
        # 获取用户信息
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({"code": 1002, "msg": "用户不存在"}), 404
        
        # 获取最近记录
        cursor.execute('''
            SELECT record_id, date, text, image_url, frame_cost 
            FROM daily_records 
            WHERE user_id = ? 
            ORDER BY date DESC 
            LIMIT 10
        ''', (user_id,))
        recent_records = cursor.fetchall()
        
        # 获取总点赞数
        cursor.execute('''
            SELECT COUNT(*) FROM likes l 
            JOIN daily_records r ON l.record_id = r.record_id 
            WHERE r.user_id = ?
        ''', (user_id,))
        total_likes = cursor.fetchone()[0]
        
        # 格式化最近记录
        formatted_records = []
        for record in recent_records:
            formatted_records.append({
                "record_id": record[0],
                "date": record[1],
                "text": record[2],
                "image_url": record[3],
                "frame_cost": record[4],
                "like_count": 0  # 简化版本
            })
        
        return jsonify({
            "code": 0,
            "msg": "success",
            "data": {
                "user_stats": {
                    "lived_frames": user[4],
                    "current_frames": user[5],
                    "total_records": len(recent_records),
                    "total_likes": total_likes
                },
                "recent_records": formatted_records
            }
        })
        
    except Exception as e:
        print(f"获取档案失败: {e}")
        return jsonify({"code": 500, "msg": "服务器内部错误"}), 500

@app.route('/api/annual-report', methods=['GET'])
def get_annual_report():
    """获取年度报告"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"code": 1001, "msg": "缺少用户ID"}), 400
        
        db = get_db()
        cursor = db.cursor()
        
        # 获取用户信息
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({"code": 1002, "msg": "用户不存在"}), 404
        
        # 获取年度统计
        current_year = datetime.now().year
        cursor.execute('''
            SELECT COUNT(*) FROM daily_records 
            WHERE user_id = ? AND strftime('%Y', date) = ?
        ''', (user_id, str(current_year)))
        total_records = cursor.fetchone()[0]
        
        # 获取总点赞数
        cursor.execute('''
            SELECT COUNT(*) FROM likes l 
            JOIN daily_records r ON l.record_id = r.record_id 
            WHERE r.user_id = ?
        ''', (user_id,))
        total_likes = cursor.fetchone()[0]
        
        return jsonify({
            "code": 0,
            "msg": "success",
            "data": {
                "total_records": total_records,
                "streak_days": 0,  # 简化版本
                "total_likes": total_likes,
                "top_liked_record": "暂无",
                "achievements": ["继续努力，创造更多精彩瞬间"],
                "system_letter": "感谢你坚持记录生活的每一帧"
            }
        })
        
    except Exception as e:
        print(f"获取年度报告失败: {e}")
        return jsonify({"code": 500, "msg": "服务器内部错误"}), 500

@app.route('/api/export', methods=['GET'])
def export_data():
    """导出数据"""
    try:
        user_id = request.args.get('user_id')
        if not user_id:
            return jsonify({"code": 1001, "msg": "缺少用户ID"}), 400
        
        db = get_db()
        cursor = db.cursor()
        
        # 获取用户信息
        cursor.execute('SELECT * FROM users WHERE user_id = ?', (user_id,))
        user = cursor.fetchone()
        if not user:
            return jsonify({"code": 1002, "msg": "用户不存在"}), 404
        
        # 获取所有记录
        cursor.execute('SELECT * FROM daily_records WHERE user_id = ? ORDER BY date', (user_id,))
        records = cursor.fetchall()
        
        # 获取所有交易记录
        cursor.execute('SELECT * FROM frame_transactions WHERE user_id = ? ORDER BY created_at', (user_id,))
        transactions = cursor.fetchall()
        
        export_data = {
            "user_info": {
                "user_id": user[0],
                "birth_date": user[2],
                "hundredth_birthday": user[3],
                "lived_frames": user[4],
                "current_frames": user[5]
            },
            "records": [
                {
                    "record_id": record[0],
                    "date": record[2],
                    "text": record[3],
                    "image_url": record[4],
                    "frame_cost": record[6]
                } for record in records
            ],
            "transactions": [
                {
                    "tx_id": tx[0],
                    "type": tx[2],
                    "amount": tx[3],
                    "target_date": tx[4],
                    "reason": tx[5]
                } for tx in transactions
            ],
            "export_time": datetime.now().isoformat()
        }
        
        return jsonify({
            "code": 0,
            "msg": "success",
            "data": export_data
        })
        
    except Exception as e:
        print(f"导出数据失败: {e}")
        return jsonify({"code": 500, "msg": "服务器内部错误"}), 500

if __name__ == '__main__':
    print("🎬 启动《默片》API测试服务器")
    print("📡 地址: http://localhost:5001")
    print("📚 API文档: http://localhost:5001/api")
    print("💡 这是测试版本，使用内存数据库，重启后数据会丢失")
    app.run(host='0.0.0.0', port=5001, debug=True)
