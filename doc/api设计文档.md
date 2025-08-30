# 📄 《默片》API 接口协议文档（v1.0）

```json
{
  "product": "默片",
  "version": "1.0",
  "description": "一部只属于你的无声电影，正在拍摄",
  "base_url": "https://api.mopian.life",
  "common_response": {
    "success": true,
    "code": 0,
    "msg": "success",
    "data": {}
  },
  "common_error": {
    "code": 1000,
    "msg": "请求失败，具体原因见消息"
  },
  "interfaces": [
    {
      "title": "用户初始化",
      "path": "/api/init-user",
      "method": "POST",
      "description": "用户首次注册，输入出生日期，初始化帧数",
      "request": {
        "wx_openid": { "type": "string", "desc": "微信 OpenID，唯一标识" },
        "birth_date": { "type": "string", "format": "YYYY-MM-DD", "desc": "用户出生日期" }
      },
      "response": {
        "user_id": { "type": "string", "desc": "系统生成的用户ID" },
        "hundredth_birthday": { "type": "string", "format": "YYYY-MM-DD", "desc": "百岁生日" },
        "lived_frames": { "type": "int", "desc": "已活天数，即初始帧数" },
        "current_frames": { "type": "int", "desc": "当前可用帧数" }
      }
    },
    {
      "title": "获取主时间轴",
      "path": "/api/timeline",
      "method": "GET",
      "description": "获取用户时间轴数据，用于渲染胶片视图",
      "params": {
        "user_id": { "type": "string", "required": true }
      },
      "response": {
        "current_date": { "type": "string", "format": "YYYY-MM-DD" },
        "hundredth_birthday": { "type": "string", "format": "YYYY-MM-DD" },
        "lived_frames": { "type": "int" },
        "current_frames": { "type": "int" },
        "today_recorded": { "type": "boolean" },
        "timeline": {
          "type": "array",
          "items": {
            "date": { "type": "string", "format": "YYYY-MM-DD" },
            "status": { "type": "string", "enum": ["past_unrecorded", "recorded", "not_recorded", "future"], "desc": "过去未录 / 已录 / 今日未录 / 未来" },
            "text_preview": { "type": "string", "nullable": true, "desc": "文字前10字" },
            "image_preview": { "type": "string", "nullable": true, "desc": "图片缩略图URL" }
          }
        }
      }
    },
    {
      "title": "提交每日记录",
      "path": "/api/record",
      "method": "POST",
      "description": "用户录入今日帧，图文至少一项",
      "request": {
        "user_id": { "type": "string" },
        "date": { "type": "string", "format": "YYYY-MM-DD" },
        "text": { "type": "string", "maxLength": 200, "nullable": true },
        "image_url": { "type": "string", "nullable": true, "desc": "图片上传后返回的CDN地址" }
      },
      "response": {
        "record_id": { "type": "string" },
        "frame_balance": { "type": "int", "desc": "提交后剩余帧数" }
      },
      "rules": [
        "date 必须是今天",
        "text 和 image 至少填一项",
        "同一用户同一天只能提交一次"
      ]
    },
    {
      "title": "补签/修改/删除记录（消耗帧）",
      "path": "/api/record/override",
      "method": "POST",
      "description": "用户对历史记录进行操作，需消耗帧",
      "request": {
        "user_id": { "type": "string" },
        "target_date": { "type": "string", "format": "YYYY-MM-DD" },
        "action": { "type": "string", "enum": ["resent", "edit", "delete"] },
        "text": { "type": "string", "maxLength": 200, "nullable": true },
        "image_url": { "type": "string", "nullable": true }
      },
      "response": {
        "success": { "type": "boolean" },
        "consumed_frames": { "type": "int", "desc": "本次消耗帧数" },
        "frame_balance": { "type": "int", "desc": "操作后剩余帧数" }
      },
      "rules": [
        "consumed_frames = min(100, max(10, floor(sqrt(days_diff) * 5)))",
        "用户当前帧数必须 >= 消耗帧数",
        "不可操作未来日期"
      ]
    },
    {
      "title": "点赞（播放他人帧）",
      "path": "/api/like",
      "method": "POST",
      "description": "用户为他人记录点赞，消耗1帧",
      "request": {
        "user_id": { "type": "string", "desc": "点赞者ID" },
        "record_id": { "type": "string", "desc": "被点赞的记录ID" }
      },
      "response": {
        "success": { "type": "boolean" },
        "frame_balance": { "type": "int", "desc": "点赞后剩余帧数" }
      },
      "rules": [
        "不能点赞自己的记录",
        "每日最多3次（按 created_at 限制）",
        "目标记录必须已公开（或超过7天私密期）"
      ]
    },
    {
      "title": "获取档案室数据",
      "path": "/api/archive",
      "method": "GET",
      "description": "获取用户档案室内容，包括帧数、成就、系统信等",
      "params": {
        "user_id": { "type": "string", "required": true }
      },
      "response": {
        "frame_balance": { "type": "int" },
        "total_records": { "type": "int", "desc": "已录入总帧数" },
        "streak_days": { "type": "int", "desc": "当前连续记录天数" },
        "top_liked_records": {
          "type": "array",
          "desc": "被播放次数最多的记录",
          "items": {
            "date": { "type": "string", "format": "YYYY-MM-DD" },
            "text": { "type": "string" },
            "play_count": { "type": "int" }
          }
        },
        "system_letters": {
          "type": "array",
          "desc": "已接收的系统信",
          "items": {
            "title": { "type": "string" },
            "trigger_day": { "type": "string", "format": "YYYY-MM-DD" },
            "received_at": { "type": "datetime" }
          }
        }
      }
    },
    {
      "title": "生成年度默片（H5）",
      "path": "/api/annual-report",
      "method": "GET",
      "description": "返回用户某一年的年度默片H5页面链接",
      "params": {
        "user_id": { "type": "string" },
        "year": { "type": "int", "example": 2025 }
      },
      "response": {
        "url": { "type": "string", "desc": "H5页面URL" },
        "available": { "type": "boolean", "desc": "是否已生成" }
      },
      "rules": [
        "仅对已完成的年份开放",
        "每年1月1日触发异步生成任务"
      ]
    },
    {
      "title": "数据导出（用户请求）",
      "path": "/api/export",
      "method": "GET",
      "description": "用户导出自己所有记录的JSON文件",
      "params": {
        "user_id": { "type": "string" }
      },
      "response": {
        "download_url": { "type": "string", "desc": "临时下载链接" }
      },
      "rules": [
        "返回包含所有 record 的完整 JSON",
        "链接有效期24小时"
      ]
    }
  ],
  "data_models": [
    {
      "name": "User",
      "fields": [
        { "field": "user_id", "type": "string", "index": "primary" },
        { "field": "wx_openid", "type": "string", "index": "unique" },
        { "field": "birth_date", "type": "date" },
        { "field": "hundredth_birthday", "type": "date" },
        { "field": "lived_frames", "type": "int" },
        { "field": "current_frames", "type": "int" },
        { "field": "created_at", "type": "datetime" }
      ]
    },
    {
      "name": "DailyRecord",
      "fields": [
        { "field": "record_id", "type": "string", "index": "primary" },
        { "field": "user_id", "type": "string", "index": "index" },
        { "field": "date", "type": "date", "index": "unique_composite: user_id + date" },
        { "field": "text", "type": "text", "maxLength": 200 },
        { "field": "image_url", "type": "string", "nullable": true },
        { "field": "is_private", "type": "boolean", "default": false },
        { "field": "created_at", "type": "datetime" },
        { "field": "frame_cost", "type": "int", "default": 0 }
      ]
    },
    {
      "name": "FrameTransaction",
      "fields": [
        { "field": "tx_id", "type": "string" },
        { "field": "user_id", "type": "string" },
        { "field": "type", "type": "string", "enum": ["initial", "reward", "consume_edit", "consume_resent", "consume_like"] },
        { "field": "amount", "type": "int" },
        { "field": "target_date", "type": "date", "nullable": true },
        { "field": "reason", "type": "string" },
        { "field": "created_at", "type": "datetime" }
      ]
    },
    {
      "name": "Like",
      "fields": [
        { "field": "like_id", "type": "string" },
        { "field": "user_id", "type": "string" },
        { "field": "record_id", "type": "string" },
        { "field": "created_at", "type": "datetime" }
      ],
      "constraints": [
        "唯一索引: user_id + record_id",
        "外键: record_id → DailyRecord.record_id"
      ]
    }
  ],
  "notes": [
    "所有接口需校验 user_id 合法性",
    "图片上传由小程序端调用 CDN 签名后直传，成功后传 image_url 给 /api/record",
    "建议使用 Serverless 架构（如腾讯云函数）降低运维成本",
    "系统信由后台定时任务触发，写入用户档案"
  ]
}
```
