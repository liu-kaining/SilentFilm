// app.js
App({
  globalData: {
    userInfo: null,
    user: null,
    baseURL: 'http://localhost:5001/api'
  },

  onLaunch() {
    console.log('《默片》启动');
    
    // 检查登录状态
    this.checkLoginStatus();
  },

  onShow() {
    console.log('《默片》显示');
  },

  onHide() {
    console.log('《默片》隐藏');
  },

  // 检查登录状态
  checkLoginStatus() {
    const user = wx.getStorageSync('user');
    if (user) {
      this.globalData.user = user;
      console.log('用户已登录:', user.user_id);
    } else {
      console.log('用户未登录');
    }
  },

  // 微信登录
  wxLogin() {
    return new Promise((resolve, reject) => {
      wx.login({
        success: (res) => {
          if (res.code) {
            console.log('微信登录成功，code:', res.code);
            // 这里应该调用后端接口获取openid
            // 暂时使用模拟数据
            resolve({
              openid: 'test_openid_' + Date.now()
            });
          } else {
            reject(new Error('微信登录失败'));
          }
        },
        fail: reject
      });
    });
  },

  // 初始化用户
  async initUser(birthDate) {
    try {
      const loginResult = await this.wxLogin();
      const response = await this.request('/init-user', {
        method: 'POST',
        data: {
          wx_openid: loginResult.openid,
          birth_date: birthDate
        }
      });

      this.globalData.user = response;
      wx.setStorageSync('user', response);
      
      console.log('用户初始化成功:', response);
      return response;
    } catch (error) {
      console.error('用户初始化失败:', error);
      throw error;
    }
  },

  // 网络请求封装
  request(url, options = {}) {
    return new Promise((resolve, reject) => {
      wx.request({
        url: this.globalData.baseURL + url,
        method: options.method || 'GET',
        data: options.data || {},
        header: {
          'Content-Type': 'application/json',
          ...options.header
        },
        success: (res) => {
          if (res.data.code === 0) {
            resolve(res.data.data);
          } else {
            reject(res.data);
          }
        },
        fail: (error) => {
          console.error('请求失败:', error);
          reject(error);
        }
      });
    });
  },

  // 显示提示
  showToast(title, icon = 'none') {
    wx.showToast({
      title,
      icon,
      duration: 2000
    });
  },

  // 显示加载
  showLoading(title = '加载中...') {
    wx.showLoading({
      title,
      mask: true
    });
  },

  // 隐藏加载
  hideLoading() {
    wx.hideLoading();
  }
});
