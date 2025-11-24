-- API密码更新SQL脚本
-- 使用方法：在SQLite客户端中执行这些命令

-- 1. 查看当前密码类型
SELECT password_type, created_at, updated_at FROM api_passwords;

-- 2. 更新管理员密码（将 'new_admin_password' 替换为您的新密码）
-- 注意：需要先计算SHA256哈希值
UPDATE api_passwords 
SET password_hash = '计算出的SHA256哈希值', 
    updated_at = CURRENT_TIMESTAMP 
WHERE password_type = 'admin';

-- 3. 更新上传密码（将 'new_upload_password' 替换为您的新密码）
-- 注意：需要先计算SHA256哈希值
UPDATE api_passwords 
SET password_hash = '计算出的SHA256哈希值', 
    updated_at = CURRENT_TIMESTAMP 
WHERE password_type = 'upload';

-- 4. 添加新的密码类型（如果需要）
INSERT INTO api_passwords (password_type, password_hash) 
VALUES ('new_type', '计算出的SHA256哈希值');

-- 5. 验证更新结果
SELECT password_type, updated_at FROM api_passwords;


