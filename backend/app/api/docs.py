from flask import Blueprint, jsonify

docs_bp = Blueprint('docs', __name__)

@docs_bp.route('/api')
def api_docs():
    """API文档"""
    return jsonify({
        "name": "《默片》API",
        "version": "1.0.0",
        "description": "一部只属于你的无声电影，正在拍摄",
        "base_url": "http://localhost:5000",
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
        "response_format": {
            "success": {
                "code": 0,
                "msg": "success",
                "data": {}
            },
            "error": {
                "code": 1001,
                "msg": "错误信息"
            }
        }
    })
