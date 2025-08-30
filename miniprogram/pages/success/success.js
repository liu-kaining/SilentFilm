// pages/success/success.js
const app = getApp();

Page({
  data: {
    frameNumber: 0,
    recordId: ''
  },

  onLoad(options) {
    console.log('成功页面加载', options);
    
    if (options.recordId) {
      this.setData({ recordId: options.recordId });
    }
    
    // 获取用户信息计算帧数
    const user = app.globalData.user;
    if (user) {
      this.setData({ frameNumber: user.lived_frames });
    }
    
    // 2秒后自动返回
    setTimeout(() => {
      this.onBackToTimeline();
    }, 2000);
  },

  // 返回胶片页面
  onBackToTimeline() {
    wx.switchTab({
      url: '/pages/index/index'
    });
  },

  // 查看档案室
  onViewArchive() {
    wx.switchTab({
      url: '/pages/archive/archive'
    });
  }
});
