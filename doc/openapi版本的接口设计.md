---

# 📄 《默片》OpenAPI 3.0 规范文档（Swagger 格式）

```json
{
  "openapi": "3.0.0",
  "info": {
    "title": "默片 API",
    "description": "一部只属于你的无声电影，正在拍摄。\n用户通过录入每日‘帧’，构建自己的生命默片。",
    "version": "1.0.0",
    "contact": {
      "name": "默片产品团队"
    }
  },
  "servers": [
    {
      "url": "https://api.mopian.life",
      "description": "生产环境"
    },
    {
      "url": "https://staging.api.mopian.life",
      "description": "测试环境"
    }
  ],
  "paths": {
    "/api/init-user": {
      "post": {
        "summary": "用户初始化",
        "description": "用户首次注册，输入出生日期，初始化帧数",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/InitUserRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "成功初始化用户",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/InitUserResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/timeline": {
      "get": {
        "summary": "获取主时间轴",
        "description": "获取用户时间轴数据，用于渲染胶片视图",
        "parameters": [
          {
            "name": "user_id",
            "in": "query",
            "required": true,
            "schema": {
              "type": "string"
            },
            "description": "用户ID"
          }
        ],
        "responses": {
          "200": {
            "description": "返回时间轴数据",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/TimelineResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/record": {
      "post": {
        "summary": "提交每日记录",
        "description": "用户录入今日帧，图文至少一项",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/SubmitRecordRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "记录提交成功",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/SubmitRecordResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/record/override": {
      "post": {
        "summary": "补签/修改/删除记录（消耗帧）",
        "description": "用户对历史记录进行操作，需消耗帧",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/OverrideRecordRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "操作成功",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/OverrideRecordResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/like": {
      "post": {
        "summary": "点赞（播放他人帧）",
        "description": "用户为他人记录点赞，消耗1帧",
        "requestBody": {
          "required": true,
          "content": {
            "application/json": {
              "schema": {
                "$ref": "#/components/schemas/LikeRequest"
              }
            }
          }
        },
        "responses": {
          "200": {
            "description": "点赞成功",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/LikeResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/archive": {
      "get": {
        "summary": "获取档案室数据",
        "description": "获取用户档案室内容，包括帧数、成就、系统信等",
        "parameters": [
          {
            "name": "user_id",
            "in": "query",
            "required": true,
            "schema": {
              "type": "string"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "返回档案室数据",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ArchiveResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/annual-report": {
      "get": {
        "summary": "生成年度默片（H5）",
        "description": "返回用户某一年的年度默片H5页面链接",
        "parameters": [
          {
            "name": "user_id",
            "in": "query",
            "required": true,
            "schema": {
              "type": "string"
            }
          },
          {
            "name": "year",
            "in": "query",
            "required": true,
            "schema": {
              "type": "integer"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "返回H5页面链接",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/AnnualReportResponse"
                }
              }
            }
          }
        }
      }
    },
    "/api/export": {
      "get": {
        "summary": "数据导出（用户请求）",
        "description": "用户导出自己所有记录的JSON文件",
        "parameters": [
          {
            "name": "user_id",
            "in": "query",
            "required": true,
            "schema": {
              "type": "string"
            }
          }
        ],
        "responses": {
          "200": {
            "description": "返回下载链接",
            "content": {
              "application/json": {
                "schema": {
                  "$ref": "#/components/schemas/ExportResponse"
                }
              }
            }
          }
        }
      }
    }
  },
  "components": {
    "schemas": {
      "BaseResponse": {
        "type": "object",
        "properties": {
          "code": { "type": "integer", "example": 0 },
          "msg": { "type": "string", "example": "success" }
        },
        "required": ["code", "msg"]
      },
      "InitUserRequest": {
        "type": "object",
        "properties": {
          "wx_openid": { "type": "string", "example": "oABC123" },
          "birth_date": { "type": "string", "format": "date", "example": "1990-05-12" }
        },
        "required": ["wx_openid", "birth_date"]
      },
      "InitUserResponse": {
        "allOf": [
          { "$ref": "#/components/schemas/BaseResponse" },
          {
            "type": "object",
            "properties": {
              "data": {
                "type": "object",
                "properties": {
                  "user_id": { "type": "string", "example": "u-123" },
                  "hundredth_birthday": { "type": "string", "format": "date", "example": "2090-05-12" },
                  "lived_frames": { "type": "integer", "example": 19873 },
                  "current_frames": { "type": "integer", "example": 19873 }
                }
              }
            }
          }
        ]
      },
      "TimelineResponse": {
        "allOf": [
          { "$ref": "#/components/schemas/BaseResponse" },
          {
            "type": "object",
            "properties": {
              "data": {
                "type": "object",
                "properties": {
                  "current_date": { "type": "string", "format": "date" },
                  "hundredth_birthday": { "type": "string", "format": "date" },
                  "lived_frames": { "type": "integer" },
                  "current_frames": { "type": "integer" },
                  "today_recorded": { "type": "boolean" },
                  "timeline": {
                    "type": "array",
                    "items": {
                      "type": "object",
                      "properties": {
                        "date": { "type": "string", "format": "date" },
                        "status": { "type": "string", "enum": ["past_unrecorded", "recorded", "not_recorded", "future"] },
                        "text_preview": { "type": "string", "nullable": true },
                        "image_preview": { "type": "string", "nullable": true }
                      }
                    }
                  }
                }
              }
            }
          }
        ]
      },
      "SubmitRecordRequest": {
        "type": "object",
        "properties": {
          "user_id": { "type": "string" },
          "date": { "type": "string", "format": "date" },
          "text": { "type": "string", "maxLength": 200, "nullable": true },
          "image_url": { "type": "string", "nullable": true }
        },
        "required": ["user_id", "date"],
        "minProperties": 3
      },
      "SubmitRecordResponse": {
        "allOf": [
          { "$ref": "#/components/schemas/BaseResponse" },
          {
            "type": "object",
            "properties": {
              "data": {
                "type": "object",
                "properties": {
                  "record_id": { "type": "string" },
                  "frame_balance": { "type": "integer" }
                }
              }
            }
          }
        ]
      },
      "OverrideRecordRequest": {
        "type": "object",
        "properties": {
          "user_id": { "type": "string" },
          "target_date": { "type": "string", "format": "date" },
          "action": { "type": "string", "enum": ["resent", "edit", "delete"] },
          "text": { "type": "string", "maxLength": 200, "nullable": true },
          "image_url": { "type": "string", "nullable": true }
        },
        "required": ["user_id", "target_date", "action"]
      },
      "OverrideRecordResponse": {
        "allOf": [
          { "$ref": "#/components/schemas/BaseResponse" },
          {
            "type": "object",
            "properties": {
              "data": {
                "type": "object",
                "properties": {
                  "success": { "type": "boolean" },
                  "consumed_frames": { "type": "integer" },
                  "frame_balance": { "type": "integer" }
                }
              }
            }
          }
        ]
      },
      "LikeRequest": {
        "type": "object",
        "properties": {
          "user_id": { "type": "string" },
          "record_id": { "type": "string" }
        },
        "required": ["user_id", "record_id"]
      },
      "LikeResponse": {
        "allOf": [
          { "$ref": "#/components/schemas/BaseResponse" },
          {
            "type": "object",
            "properties": {
              "data": {
                "type": "object",
                "properties": {
                  "success": { "type": "boolean" },
                  "frame_balance": { "type": "integer" }
                }
              }
            }
          }
        ]
      },
      "ArchiveResponse": {
        "allOf": [
          { "$ref": "#/components/schemas/BaseResponse" },
          {
            "type": "object",
            "properties": {
              "data": {
                "type": "object",
                "properties": {
                  "frame_balance": { "type": "integer" },
                  "total_records": { "type": "integer" },
                  "streak_days": { "type": "integer" },
                  "top_liked_records": {
                    "type": "array",
                    "items": {
                      "type": "object",
                      "properties": {
                        "date": { "type": "string", "format": "date" },
                        "text": { "type": "string" },
                        "play_count": { "type": "integer" }
                      }
                    }
                  },
                  "system_letters": {
                    "type": "array",
                    "items": {
                      "type": "object",
                      "properties": {
                        "title": { "type": "string" },
                        "trigger_day": { "type": "string", "format": "date" },
                        "received_at": { "type": "string", "format": "date-time" }
                      }
                    }
                  }
                }
              }
            }
          }
        ]
      },
      "AnnualReportResponse": {
        "allOf": [
          { "$ref": "#/components/schemas/BaseResponse" },
          {
            "type": "object",
            "properties": {
              "data": {
                "type": "object",
                "properties": {
                  "url": { "type": "string", "format": "uri" },
                  "available": { "type": "boolean" }
                }
              }
            }
          }
        ]
      },
      "ExportResponse": {
        "allOf": [
          { "$ref": "#/components/schemas/BaseResponse" },
          {
            "type": "object",
            "properties": {
              "data": {
                "type": "object",
                "properties": {
                  "download_url": { "type": "string", "format": "uri" }
                }
              }
            }
          }
        ]
      }
    }
  }
}
```