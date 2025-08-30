import requests
from flask import current_app
from wechatpy.client import WeChatClient
from wechatpy.exceptions import WeChatClientException

def verify_wx_login(code):
    """验证微信小程序登录
    
    Args:
        code (str): 微信小程序登录code
        
    Returns:
        dict: 包含openid和session_key的字典
    """
    appid = current_app.config.get('WECHAT_APPID')
    secret = current_app.config.get('WECHAT_SECRET')
    
    if not appid or not secret:
        raise ValueError("微信小程序配置不完整")
    
    try:
        client = WeChatClient(appid, secret)
        session_info = client.wxa.code_to_session(code)
        
        return {
            'openid': session_info['openid'],
            'session_key': session_info['session_key'],
            'unionid': session_info.get('unionid')
        }
    except WeChatClientException as e:
        raise ValueError(f"微信登录验证失败: {e}")

def get_wx_user_info(openid):
    """获取微信用户信息（如果需要）"""
    # 注意：小程序无法直接获取用户信息，需要通过用户授权
    # 这里只是示例，实际使用时需要根据具体需求调整
    pass
