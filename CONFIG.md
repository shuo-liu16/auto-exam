# 配置说明

## 环境变量配置

本项目支持通过环境变量配置敏感信息，避免硬编码。

### 1. 创建 .env 文件

在项目根目录创建 `.env` 文件：

```bash
# 复制示例文件
cp .env.example .env

# 编辑配置文件
nano .env
```

### 2. 配置项说明

| 环境变量 | 说明 | 默认值 | 必需 |
|---------|------|--------|------|
| `DOUBAO_API_KEY` | 豆包AI API密钥 | - | 是 |
| `DOUBAO_API_URL` | 豆包AI API地址 | `https://ark.cn-beijing.volces.com/api/v3` | 否 |
| `DOUBAO_MODEL` | 豆包AI模型ID | - | 是 |
| `API_TIMEOUT` | API超时时间(秒) | `30` | 否 |
| `MAX_TOKENS` | 最大Token数 | `150` | 否 |
| `ENABLE_LOGGING` | 是否启用日志 | `true` | 否 |
| `DEFAULT_USERNAME` | 默认用户名 | - | 否 |
| `DEFAULT_PASSWORD` | 默认密码 | - | 否 |

### 3. .env 文件示例

```env
# 豆包AI API配置
DOUBAO_API_KEY=your_actual_api_key_here
DOUBAO_API_URL=https://ark.cn-beijing.volces.com/api/v3
DOUBAO_MODEL=your_actual_model_id_here

# API超时设置
API_TIMEOUT=30
MAX_TOKENS=150

# 日志配置
ENABLE_LOGGING=true

# 默认登录信息（可选）
DEFAULT_USERNAME=your_username
DEFAULT_PASSWORD=your_password
```

## 考试配置文件

### 1. exams_config.json

考试配置文件包含所有考试的详细信息。该文件包含敏感信息，已被添加到 `.gitignore`。

### 2. 配置示例

```json
{
  "exams": [
    {
      "name": "计算机基础考试",
      "login_url": "https://example.com/login",
      "exam_url": "https://example.com/exam",
      "username": "your_username",
      "password": "your_password"
    }
  ]
}
```

### 3. 自动生成配置文件

如果 `exams_config.json` 不存在，程序会自动创建示例配置文件：

```bash
python main.py
```

## 安全注意事项

### 1. 不要提交敏感文件

以下文件包含敏感信息，已被添加到 `.gitignore`：

- `.env` - 环境变量配置
- `exams_config.json` - 考试配置
- `src/driver/` - ChromeDriver
- `*.png`, `*.jpg` - 截图文件
- `*.log` - 日志文件

### 2. 环境变量优先级

配置读取优先级（从高到低）：

1. 环境变量
2. .env 文件
3. 代码中的默认值

### 3. 验证配置

程序启动时会自动验证必要的配置项：

```python
from src.config import validate_config
validate_config()
```

## 部署说明

### 1. 开发环境

1. 复制 `.env.example` 为 `.env`
2. 填写实际的配置值
3. 运行程序

### 2. 生产环境

1. 设置系统环境变量
2. 或者创建 `.env` 文件
3. 确保敏感文件不被提交到版本控制

### 3. Docker 部署

```dockerfile
# 使用环境变量
ENV DOUBAO_API_KEY=your_key
ENV DOUBAO_MODEL=your_model
```

## 故障排除

### 1. 配置验证失败

```
⚠️ 配置警告: 请设置 DOUBAO_API_KEY 环境变量或在 .env 文件中配置
```

**解决方案**：
- 检查 `.env` 文件是否存在
- 确认环境变量名称正确
- 验证配置值不为空

### 2. 环境变量未生效

**解决方案**：
- 重启终端/IDE
- 确认 `.env` 文件在正确位置
- 检查环境变量名称拼写

### 3. 配置文件权限问题

**解决方案**：
```bash
chmod 600 .env  # 限制文件权限
```
