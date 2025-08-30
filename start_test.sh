#!/bin/bash

echo "🎬 启动《默片》测试环境"
echo "================================"

# 检查后端服务是否运行
echo "1. 检查后端服务..."
if curl -s http://localhost:5001/api/docs > /dev/null; then
    echo "✅ 后端服务已运行在 http://localhost:5001"
else
    echo "❌ 后端服务未运行，正在启动..."
    cd backend
    source venv/bin/activate
    python run.py 5001 &
    sleep 3
    cd ..
fi

# 打开测试页面
echo "2. 打开API测试页面..."
if command -v open > /dev/null; then
    open test_api.html
    echo "✅ 已在浏览器中打开测试页面"
else
    echo "📝 请手动在浏览器中打开: file://$(pwd)/test_api.html"
fi

echo ""
echo "🎯 测试步骤："
echo "1. 在浏览器中测试API连接"
echo "2. 初始化一个测试用户"
echo "3. 测试各个API功能"
echo ""
echo "📱 微信小程序测试："
echo "1. 下载微信开发者工具"
echo "2. 导入 miniprogram 目录"
echo "3. 填入你的小程序 AppID"
echo "4. 开始调试"
echo ""
echo "🔗 相关链接："
echo "- 微信开发者工具: https://developers.weixin.qq.com/miniprogram/dev/devtools/download.html"
echo "- 后端API文档: http://localhost:5001/api"
echo ""
echo "按 Ctrl+C 停止后端服务"
