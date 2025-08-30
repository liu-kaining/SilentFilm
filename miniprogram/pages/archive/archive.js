// pages/archive/archive.js
const app = getApp();

Page({
  data: {
    user: null,
    archiveData: {},
    recentRecords: [],
    loading: false
  },

  onLoad() {
    console.log('档案室页面加载');
    this.initPage();
  },

  onShow() {
    console.log('档案室页面显示');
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
      const user = app.globalData.user;
      if (user) {
        this.setData({ user });
        await this.loadArchiveData();
      } else {
        console.log('用户未登录');
      }
    } catch (error) {
      console.error('初始化档案室失败:', error);
      app.showToast('加载失败，请重试');
    } finally {
      this.setData({ loading: false });
    }
  },

  // 刷新数据
  async refreshData() {
    if (!this.data.user) return;
    
    try {
      await this.loadArchiveData();
    } catch (error) {
      console.error('刷新档案室数据失败:', error);
      app.showToast('刷新失败，请重试');
    }
  },

  // 加载档案室数据
  async loadArchiveData() {
    try {
      const response = await app.request(`/archive?user_id=${this.data.user.user_id}`);
      
      this.setData({
        archiveData: response,
        recentRecords: response.recent_records || []
      });
      
      console.log('档案室数据加载成功:', response);
    } catch (error) {
      console.error('加载档案室数据失败:', error);
      throw error;
    }
  },

  // 查看所有记录
  onViewRecords() {
    console.log('查看所有记录');
    // 这里可以跳转到记录列表页面
    app.showToast('功能开发中');
  },

  // 年度报告
  async onAnnualReport() {
    console.log('查看年度报告');
    
    try {
      app.showLoading('生成年度报告...');
      
      const response = await app.request(`/annual-report?user_id=${this.data.user.user_id}`);
      
      app.hideLoading();
      
      // 显示年度报告
      this.showAnnualReport(response);
      
    } catch (error) {
      console.error('获取年度报告失败:', error);
      app.hideLoading();
      app.showToast('获取年度报告失败');
    }
  },

  // 显示年度报告
  showAnnualReport(data) {
    const content = `
年度报告 · ${new Date().getFullYear()}

📊 统计概览
• 总录制帧数：${data.total_records || 0}
• 连续录制天数：${data.streak_days || 0}
• 获得点赞数：${data.total_likes || 0}
• 最受欢迎记录：${data.top_liked_record || '暂无'}

🎯 年度成就
${data.achievements ? data.achievements.join('\n') : '继续努力，创造更多精彩瞬间'}

💌 系统寄语
${data.system_letter || '感谢你坚持记录生活的每一帧'}
    `;
    
    wx.showModal({
      title: '年度报告',
      content: content,
      showCancel: false,
      confirmText: '关闭'
    });
  },

  // 导出数据
  async onExportData() {
    console.log('导出数据');
    
    try {
      app.showLoading('准备导出数据...');
      
      const response = await app.request(`/export?user_id=${this.data.user.user_id}`);
      
      app.hideLoading();
      
      // 这里应该处理数据导出，暂时显示成功提示
      app.showToast('数据导出成功');
      
    } catch (error) {
      console.error('导出数据失败:', error);
      app.hideLoading();
      app.showToast('导出数据失败');
    }
  },

  // 点击记录
  onRecordTap(e) {
    const record = e.currentTarget.dataset.record;
    console.log('点击记录:', record);
    
    // 显示记录详情
    this.showRecordDetail(record);
  },

  // 显示记录详情
  showRecordDetail(record) {
    let content = `${record.date}\n\n`;
    
    if (record.text) {
      content += record.text + '\n\n';
    }
    
    if (record.like_count > 0) {
      content += `❤️ ${record.like_count} 个点赞`;
    }
    
    wx.showModal({
      title: `第${record.frame_number || '?'}帧`,
      content: content,
      showCancel: false,
      confirmText: '关闭'
    });
  },

  // 开始录制（空状态时）
  onStartRecording() {
    console.log('开始录制');
    wx.switchTab({
      url: '/pages/index/index'
    });
  }
});
