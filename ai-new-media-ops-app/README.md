# AI新媒体运营助手

> 计算机 + 新媒体运营交叉实践项目  
> 基于 Flask + Bootstrap 5 + MySQL + 大模型 API 构建

## 项目简介

专为校园新媒体运营打造的 AI 辅助工具，覆盖从选题策划到内容发布的全流程：

- **选题策划**：根据账号类型和主题生成爆款选题
- **爆款标题**：高情绪张力的标题创作
- **视频脚本**：分镜头脚本一键生成
- **多平台文案**：抖音/小红书/视频号适配文案
- **标签推荐**：精准话题标签 + 覆盖人群分析
- **封面提示词**：可直接用于 AI 绘图的描述词
- **评论回复**：智能生成亲民互动回复
- **发布计划**：周度内容排期表

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | HTML5 + Bootstrap 5 + Chart.js |
| 后端 | Flask 3 + Jinja2 |
| 数据库 | MySQL + SQLAlchemy（开发环境可用 SQLite） |
| AI | 大模型 API（兼容 OpenAI / DeepSeek / 通义千问） |
| 认证 | Flask-Login |

## 快速开始

### 1. 安装依赖

```bash
cd ai-new-media-ops-app
pip install -r requirements.txt
```

### 2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env，填入你的 LLM_API_KEY
```

### 3. 初始化数据库

```bash
# 开发环境（SQLite，开箱即用）
flask --app app init-db

# 或直接用 Python
python app.py
```

### 4. 启动应用

```bash
python app.py
```

访问 http://localhost:5000

## 公网部署（任何人都能用）

### 方式一：Render（推荐，免费）

1. 注册 [Render](https://render.com) 账号（可用 GitHub 直接登录）
2. 将项目上传到 GitHub
3. 在 Render 中点击 "New Web Service" → 连接你的 GitHub 仓库
4. Render 会自动读取 `render.yaml`，无需手动配置
5. 在 Environment 里填入 `LLM_API_KEY` 等环境变量
6. 点 "Create Web Service"，3分钟后拿到公网 URL（如 `https://mediaops.onrender.com`）

### 方式二：Railway（备选）

1. 注册 [Railway](https://railway.app)
2. 新建项目 → "Deploy from GitHub repo"
3. 添加环境变量 `LLM_API_KEY`、`LLM_API_BASE`、`LLM_MODEL`
4. 自动部署，获得公网 URL

### 已经准备好的部署文件

| 文件 | 作用 |
|------|------|
| `Procfile` | 生产进程配置（gunicorn） |
| `render.yaml` | Render 一键部署配置 |
| `requirements.txt` | 含 gunicorn 生产依赖 |
| `config.py` | 生产环境自动 SQLite + PostgreSQL 兼容 |

## 项目结构

```
ai-new-media-ops-app/
├── app.py                 # Flask 主应用
├── config.py              # 配置文件
├── extensions.py          # Flask 扩展
├── models.py              # 数据模型
├── requirements.txt       # Python 依赖
├── .env.example           # 环境变量模板
├── utils/
│   └── ai_client.py       # LLM API 客户端
├── templates/
│   ├── base.html          # 基础模板
│   ├── login.html         # 登录页
│   ├── register.html      # 注册页
│   ├── index.html         # 首页仪表盘
│   ├── generate.html      # 内容生成页（核心）
│   ├── history.html       # 历史记录
│   └── stats.html         # 数据统计
└── static/
    ├── css/style.css
    └── js/main.js
```

## API 说明

生成接口 `POST /api/generate`：

```json
{
  "type": "topic|headline|script|copywriting|hashtag|cover|plan|reply",
  "account_type": "校园账号",
  "platform": "抖音",
  "theme": "毕业季",
  "comment": "（仅 reply 类型需要）"
}
```

## 简历写法参考

**AI新媒体运营智能体项目**

- 基于 Flask + MySQL 开发，集成大模型 API
- 实现选题策划、标题生成、脚本生成、文案生成等核心功能
- 支持运营内容自动生成与管理
- 提升内容策划效率
