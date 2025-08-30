-- -----------------------------------------------------
-- 《默片》数据库结构脚本
-- 版本：v1.0
-- 描述：支持时间轴、帧记录、代价系统、点赞播放的完整数据模型
-- -----------------------------------------------------

-- 使用 utf8mb4 字符集（推荐）
-- CREATE DATABASE IF NOT EXISTS mopian CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
-- USE mopian;

-- ---------------------------------
-- 表1：用户表 (users)
-- ---------------------------------
CREATE TABLE `users` (
  `user_id` CHAR(20) NOT NULL COMMENT '系统生成的用户ID (u-xxx)',
  `wx_openid` VARCHAR(50) NOT NULL COMMENT '微信 OpenID，唯一标识',
  `birth_date` DATE NOT NULL COMMENT '出生日期',
  `hundredth_birthday` DATE NOT NULL COMMENT '百岁生日，用于计算总帧数',
  `lived_frames` INT NOT NULL COMMENT '注册时已活天数，即初始帧数',
  `current_frames` INT NOT NULL DEFAULT 0 COMMENT '当前可用帧数（可消耗）',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '注册时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '最后更新时间',

  PRIMARY KEY (`user_id`),
  UNIQUE KEY `uk_openid` (`wx_openid`) COMMENT '微信ID唯一',
  INDEX `idx_created` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户基本信息表';


-- ---------------------------------
-- 表2：每日记录表 (daily_records)
-- ---------------------------------
CREATE TABLE `daily_records` (
  `record_id` CHAR(20) NOT NULL COMMENT '记录ID (r-xxx)',
  `user_id` CHAR(20) NOT NULL COMMENT '用户ID',
  `date` DATE NOT NULL COMMENT '记录日期（年-月-日）',
  `text` VARCHAR(200) NULL COMMENT '文字内容，≤200字',
  `image_url` VARCHAR(500) NULL COMMENT '图片CDN地址',
  `is_private` TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否私密：0=公开，1=私密（7天后自动转公开）',
  `frame_cost` INT NOT NULL DEFAULT 0 COMMENT '补签/修改时消耗的帧数，正常提交为0',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '提交时间',
  `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,

  PRIMARY KEY (`record_id`),
  UNIQUE KEY `uk_user_date` (`user_id`, `date`) COMMENT '防止同一用户同一天重复提交',
  INDEX `idx_user_created` (`user_id`, `created_at`) COMMENT '按用户查记录流',
  INDEX `idx_user_date` (`user_id`, `date`) COMMENT '时间轴按日期查询优化',
  INDEX `idx_date` (`date`) COMMENT '按日期批量处理（如年终生成）',
  CONSTRAINT `fk_record_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='每日记录表';


-- ---------------------------------
-- 表3：帧交易记录表 (frame_transactions)
-- ---------------------------------
CREATE TABLE `frame_transactions` (
  `tx_id` CHAR(20) NOT NULL COMMENT '交易ID (t-xxx)',
  `user_id` CHAR(20) NOT NULL COMMENT '用户ID',
  `type` VARCHAR(20) NOT NULL COMMENT '交易类型：initial, reward, consume_edit, consume_resent, consume_like',
  `amount` INT NOT NULL COMMENT '正数为增加，负数为消耗',
  `target_date` DATE NULL COMMENT '操作的目标日期（如补签哪天）',
  `reason` VARCHAR(100) NULL COMMENT '说明，如"连续30天奖励"',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

  PRIMARY KEY (`tx_id`),
  INDEX `idx_user_created` (`user_id`, `created_at`) COMMENT '用户交易流水查询',
  INDEX `idx_type` (`type`) COMMENT '按交易类型统计分析',
  CONSTRAINT `fk_transaction_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`user_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='帧数变动日志表（不可变，用于审计与余额计算）';


-- ---------------------------------
-- 表4：点赞表 (likes)
-- ---------------------------------
CREATE TABLE `likes` (
  `like_id` CHAR(20) NOT NULL COMMENT '点赞ID (l-xxx)',
  `user_id` CHAR(20) NOT NULL COMMENT '点赞者用户ID',
  `record_id` CHAR(20) NOT NULL COMMENT '被点赞的记录ID',
  `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

  PRIMARY KEY (`like_id`),
  UNIQUE KEY `uk_user_record` (`user_id`, `record_id`) COMMENT '同一用户对同一记录只能点赞一次',
  INDEX `idx_record_likes` (`record_id`) COMMENT '查询某记录被点赞总数',
  INDEX `idx_user_likes` (`user_id`, `created_at`) COMMENT '查询用户点赞历史',
  CONSTRAINT `fk_like_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`user_id`) ON DELETE CASCADE,
  CONSTRAINT `fk_like_record` FOREIGN KEY (`record_id`) REFERENCES `daily_records`(`record_id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='点赞（播放）记录表';


-- -----------------------------------------------------
-- 可选扩展表（未来可用）
-- -----------------------------------------------------
-- CREATE TABLE `system_letters` (
--   `letter_id` CHAR(20) NOT NULL COMMENT '信件ID',
--   `user_id` CHAR(20) NOT NULL,
--   `title` VARCHAR(100) NOT NULL COMMENT '信件标题',
--   `trigger_day` DATE NOT NULL COMMENT '触发日期（如第30天）',
--   `received_at` DATETIME NOT NULL,
--   PRIMARY KEY (`letter_id`),
--   INDEX `idx_user_received` (`user_id`, `received_at`),
--   CONSTRAINT `fk_letter_user` FOREIGN KEY (`user_id`) REFERENCES `users`(`user_id`) ON DELETE CASCADE
-- ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统信件记录表';

-- -----------------------------------------------------
-- 结束
-- -----------------------------------------------------
-- 说明：
-- 1. 建议使用 utf8mb4 字符集，支持 emoji
-- 2. 所有 ID 建议由服务端生成（如 nanoid 或 custom id）
-- 3. `current_frames` 在 users 表中为缓存字段，需与 frame_transactions 保持一致
-- 4. 可通过定时任务每日清理已过7天的私密标记（is_private → 0）
-- -----------------------------------------------------
