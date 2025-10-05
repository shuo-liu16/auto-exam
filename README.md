# 自动答题系统 - 模块化架构

## 项目结构

本项目采用模块化设计，将原本集中在单一文件中的功能拆分为多个独立的模块，提高了代码的可维护性和可扩展性。

### 核心模块

#### 1. `browser_manager.py` - 浏览器管理模块
- **职责**: 负责浏览器的初始化、配置和基础操作
- **主要功能**:
  - 浏览器驱动初始化
  - 反检测配置
  - URL访问
  - 截图功能
  - 资源管理（上下文管理器）

#### 2. `login_handler.py` - 登录处理模块
- **职责**: 处理网站登录逻辑
- **主要功能**:
  - 用户名/密码输入
  - 登录按钮点击
  - 登录状态检测
  - 登录错误处理

#### 3. `question_parser.py` - 题目解析模块
- **职责**: 获取和解析题目及选项
- **主要功能**:
  - 题目文本提取
  - 选项信息解析
  - 题目格式化（用于AI处理）
  - 错误处理和异常管理

#### 4. `answer_handler.py` - 答案处理模块
- **职责**: 处理AI答案和选项匹配
- **主要功能**:
  - AI答案获取
  - 答案与选项匹配
  - 选项选择操作
  - 智能匹配算法

#### 5. `exam_controller.py` - 考试控制器模块
- **职责**: 协调各个模块完成完整的答题流程
- **主要功能**:
  - 模块间协调
  - 完整考试流程控制
  - 答题统计和结果管理
  - 错误处理和恢复

#### 6. `main.py` - 主模块
- **职责**: 程序入口和配置管理
- **主要功能**:
  - 配置参数设置
  - 主程序流程控制
  - 结果输出

### 辅助模块

#### `doubao_api.py` - AI API模块
- **职责**: 豆包AI API的封装
- **主要功能**:
  - API调用封装
  - 缓存机制
  - 重试机制
  - 错误处理

#### `config.py` - 配置模块
- **职责**: 系统配置管理
- **主要功能**:
  - API配置
  - 超时设置
  - 日志配置

## 模块化优势

### 1. 单一职责原则
每个模块只负责一个特定的功能领域，降低了模块间的耦合度。

### 2. 易于维护
- 问题定位更精确
- 修改影响范围更小
- 代码结构更清晰

### 3. 易于扩展
- 可以独立添加新功能模块
- 可以替换特定模块的实现
- 支持插件化架构

### 4. 易于测试
- 每个模块可以独立测试
- 支持单元测试和集成测试
- 便于模拟和mock

### 5. 代码复用
- 模块可以在其他项目中复用
- 支持不同的组合方式
- 便于功能定制

## 使用示例

### 基本使用
```python
from exam_controller import ExamController

# 使用上下文管理器确保资源正确释放
with ExamController() as exam_bot:
    result = exam_bot.run_full_exam_flow(
        login_url="登录页面URL",
        exam_url="考试页面URL", 
        username="用户名",
        password="密码"
    )
```

### 分步使用
```python
with ExamController() as exam_bot:
    # 1. 打开登录页面
    exam_bot.open_exam_page("登录页面URL")
    
    # 2. 登录
    exam_bot.login("用户名", "密码")
    
    # 3. 打开考试页面
    exam_bot.open_exam_page("考试页面URL")
    
    # 4. 开始答题
    result = exam_bot.run_exam()
```

### 模块独立使用
```python
# 只使用浏览器管理
from browser_manager import BrowserManager
with BrowserManager() as browser:
    browser.open_url("https://example.com")

# 只使用AI功能
from doubao_api import DouBaoAPI
ai = DouBaoAPI()
answer = ai.get_answer("问题文本")
```

## 扩展指南

### 添加新的网站支持
1. 继承或修改 `question_parser.py` 中的选择器
2. 根据需要调整 `login_handler.py` 中的登录逻辑
3. 在 `exam_controller.py` 中添加网站特定的配置

### 添加新的AI服务
1. 创建新的AI客户端类（参考 `doubao_api.py`）
2. 在 `answer_handler.py` 中使用新的AI客户端
3. 更新配置文件

### 添加新的答题策略
1. 在 `answer_handler.py` 中实现新的匹配算法
2. 添加配置选项来选择不同的策略
3. 在 `exam_controller.py` 中集成新策略

## 注意事项

1. **依赖管理**: 确保所有必要的依赖都已安装
2. **配置更新**: 修改配置后需要重启程序
3. **错误处理**: 各模块都有完善的错误处理机制
4. **资源管理**: 使用上下文管理器确保资源正确释放
5. **日志记录**: 各模块都有详细的日志输出

## 未来改进方向

1. **配置文件外部化**: 将配置移到外部文件
2. **插件系统**: 支持动态加载功能模块
3. **数据库支持**: 添加答题记录和历史统计
4. **Web界面**: 提供图形化操作界面
5. **多线程支持**: 支持并行处理多个考试
