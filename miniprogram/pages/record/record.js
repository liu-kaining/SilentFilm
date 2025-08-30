// pages/record/record.js
const app = getApp();

Page({
  data: {
    text: '',
    imageUrl: '',
    canSubmit: false,
    submitting: false
  },

  onLoad() {
    console.log('录入页面加载');
    this.checkCanSubmit();
  },

  // 文字输入
  onTextInput(e) {
    const text = e.detail.value;
    this.setData({ text });
    this.checkCanSubmit();
  },

  // 选择图片
  chooseImage() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePath = res.tempFilePaths[0];
        console.log('选择图片成功:', tempFilePath);
        
        // 这里应该上传到云存储，暂时使用本地路径
        this.setData({ 
          imageUrl: tempFilePath 
        });
        this.checkCanSubmit();
      },
      fail: (error) => {
        console.error('选择图片失败:', error);
        app.showToast('选择图片失败');
      }
    });
  },

  // 预览图片
  previewImage() {
    if (this.data.imageUrl) {
      wx.previewImage({
        urls: [this.data.imageUrl],
        current: this.data.imageUrl
      });
    }
  },

  // 删除图片
  removeImage() {
    this.setData({ imageUrl: '' });
    this.checkCanSubmit();
  },

  // 检查是否可以提交
  checkCanSubmit() {
    const canSubmit = this.data.text.trim() || this.data.imageUrl;
    this.setData({ canSubmit });
  },

  // 提交记录
  async onSubmit() {
    if (!this.data.canSubmit || this.data.submitting) return;
    
    this.setData({ submitting: true });
    app.showLoading('提交中...');
    
    try {
      const user = app.globalData.user;
      if (!user) {
        throw new Error('用户未登录');
      }

      // 获取今天的日期
      const today = new Date();
      const date = today.toISOString().split('T')[0]; // YYYY-MM-DD格式

      // 准备提交数据
      const submitData = {
        user_id: user.user_id,
        date: date,
        text: this.data.text.trim() || null,
        image_url: this.data.imageUrl || null
      };

      console.log('提交数据:', submitData);

      // 调用API提交记录
      const response = await app.request('/record', {
        method: 'POST',
        data: submitData
      });

      console.log('提交成功:', response);
      
      // 跳转到成功页面
      wx.redirectTo({
        url: `/pages/success/success?recordId=${response.record_id}`
      });

    } catch (error) {
      console.error('提交失败:', error);
      
      let errorMsg = '提交失败，请重试';
      if (error.msg) {
        errorMsg = error.msg;
      } else if (error.message) {
        errorMsg = error.message;
      }
      
      app.showToast(errorMsg);
    } finally {
      this.setData({ submitting: false });
      app.hideLoading();
    }
  },

  // 返回上一页
  onBack() {
    wx.navigateBack();
  }
});
