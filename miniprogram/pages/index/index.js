// pages/index/index.js
const app = getApp();

Page({
  data: {
    user: null,
    timeline: [],
    todayRecorded: false,
    loading: false
  },

  onLoad() {
    console.log('主页面加载');
    this.initPage();
  },

  onShow() {
    console.log('主页面显示');
    // 每次显示时刷新数据
    this.refreshData();
  },

  onPullDownRefresh() {
    console.log('下拉刷新');
    this.refreshData().then(() => {
      wx.stopPullDownRefresh();
    });
  },

  // 初始化页面
  async initPage() {
    this.setData({ loading: true });
    
    try {
      // 获取用户信息
      const user = app.globalData.user;
      if (user) {
        this.setData({ user });
        await this.loadTimeline();
      } else {
        console.log('用户未登录');
      }
    } catch (error) {
      console.error('初始化页面失败:', error);
      app.showToast('加载失败，请重试');
    } finally {
      this.setData({ loading: false });
    }
  },

  // 刷新数据
  async refreshData() {
    if (!this.data.user) return;
    
    try {
      await this.loadTimeline();
    } catch (error) {
      console.error('刷新数据失败:', error);
      app.showToast('刷新失败，请重试');
    }
  },

  // 加载时间轴数据
  async loadTimeline() {
    try {
      const response = await app.request(`/timeline?user_id=${this.data.user.user_id}`);
      
      this.setData({
        timeline: response.timeline,
        todayRecorded: response.today_recorded
      });
      
      console.log('时间轴数据加载成功:', response);
    } catch (error) {
      console.error('加载时间轴失败:', error);
      throw error;
    }
  },

  // 点击帧
  onFrameTap(e) {
    const { date, status } = e.currentTarget.dataset;
    console.log('点击帧:', date, status);
    
    if (status === 'not_recorded') {
      // 跳转到录入页面
      wx.navigateTo({
        url: '/pages/record/record'
      });
    } else if (status === 'recorded') {
      // 显示记录详情
      this.showRecordDetail(date);
    } else {
      // 其他状态不响应
      console.log('该帧不可操作');
    }
  },

  // 显示记录详情
  showRecordDetail(date) {
    // 找到对应的记录
    const record = this.data.timeline.find(item => item.date === date);
    if (!record) return;
    
    // 显示详情弹窗
    wx.showModal({
      title: `${date} · 第${this.data.user.lived_frames}帧`,
      content: record.text_preview || '这一天你留下了痕迹',
      showCancel: false,
      confirmText: '关闭'
    });
  },

  // 点击录入按钮
  onRecordTap() {
    console.log('点击录入按钮');
    wx.navigateTo({
      url: '/pages/record/record'
    });
  },

  // 点击开始按钮（用户未登录时）
  onStartTap() {
    console.log('点击开始按钮');
    // 跳转到用户初始化页面
    wx.navigateTo({
      url: '/pages/init/init'
    });
  },

  // 分享
  onShareAppMessage() {
    return {
      title: '《默片》- 一部只属于你的无声电影',
      path: '/pages/index/index',
      imageUrl: '/images/share.png'
    };
  }
});
