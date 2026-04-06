HEAD
# LingTrip AI 智能旅行助手

一个完整的前后端分离旅行规划项目，包含注册登录、智能行程规划、地图可视化、预算计算、行程编辑、历史方案保存，以及 PDF / 图片导出。

项目适合课程设计、毕业设计、项目展示或作为多智能体 Web 应用样例使用。

## 功能清单

- 智能行程规划：输入目的地、日期、偏好、预算、节奏后，自动生成多天行程
- 地图可视化：在地图上展示景点、餐饮、酒店点位和路线顺序
- 预算计算：自动汇总门票、餐饮、住宿、交通和其他费用
- 行程编辑：支持新增、删除、重排、修改单个行程点并实时联动预算和地图
- 用户系统：注册、登录、鉴权、个人方案持久化保存
- 方案导出：支持导出 PNG 图片和 PDF
- Demo 模式：没配置千问 Key 或高德 Key 时仍可运行演示版本

## 技术架构

### 前端

- Vue 3
- TypeScript
- Vite
- Pinia
- Vue Router
- 高德 JavaScript API 2.0
- ECharts
- html2canvas
- jsPDF

### 后端

- FastAPI
- SQLAlchemy
- SQLite
- JWT 鉴权
- Pydantic Settings

### 多智能体层

后端按照 4 个专门 Agent 组织：

- `PreferenceAgent`：提炼用户画像、偏好和预算策略
- `ItineraryAgent`：生成可编辑的旅行日程草案
- `RouteAgent`：补足地图点位并生成路线信息
- `BudgetAgent`：汇总预算明细并计算总费用 / 人均费用

### 外部服务

- 千问 DashScope OpenAI 兼容接口
- 高德地图 JavaScript API 2.0
- 高德地图 Web Service API
- 前端地图底图、点位和实时交通由高德 JS API 提供，路线与地理编码由高德 Web Service 提供

## 项目结构

```text
xhsagent/
├─ backend/
│  ├─ app/
│  │  ├─ agents/
│  │  ├─ routers/
│  │  ├─ services/
│  │  ├─ utils/
│  │  ├─ config.py
│  │  ├─ database.py
│  │  ├─ main.py
│  │  ├─ models.py
│  │  └─ schemas.py
│  ├─ .env.example
│  └─ requirements.txt
├─ frontend/
│  ├─ src/
│  │  ├─ components/
│  │  ├─ lib/
│  │  ├─ router/
│  │  ├─ stores/
│  │  ├─ utils/
│  │  ├─ views/
│  │  └─ types.ts
│  ├─ .env.example
│  └─ package.json
└─ README.md
```

## 界面说明

### 登录 / 注册页

- 强化视觉展示
- 进入系统前的品牌介绍
- 注册成功后自动登录

### 主控制台

- 左侧：用户信息、历史方案、方案切换 / 删除
- 右侧上方：规划参数、方案总览、AI 洞察
- 中部：地图与预算图表
- 下方：可编辑的多天行程编辑器

## 环境变量

### 后端 `backend/.env`

可直接从 `backend/.env.example` 复制。

```env
APP_NAME=LingTrip AI
API_V1_PREFIX=/api/v1
SECRET_KEY=change-me-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=10080
DATABASE_URL=sqlite:///./lingtrip.db
DASHSCOPE_API_KEY=
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
DASHSCOPE_MODEL=qwen-plus
AMAP_WEB_KEY=
ALLOW_DEMO_MODE=true
CORS_ORIGINS=["http://localhost:5173","http://127.0.0.1:5173"]
```

说明：

- `DASHSCOPE_API_KEY`：千问 API Key，不填则启用 Demo 规划模式
- `AMAP_WEB_KEY`：高德 Web Service Key，不填则地图点位使用本地回退坐标
- `ALLOW_DEMO_MODE=true`：建议保留，便于在没配置真实 Key 时也能演示

### 前端 `frontend/.env`

可直接从 `frontend/.env.example` 复制。

```env
VITE_API_BASE_URL=/api/v1
VITE_APP_TITLE=LingTrip AI
VITE_AMAP_JS_KEY=
VITE_AMAP_SECURITY_CODE=
VITE_AMAP_MAP_STYLE=amap://styles/normal
```

说明：

- `VITE_AMAP_JS_KEY`：高德前端 JavaScript API Key，用于真实底图展示
- `VITE_AMAP_SECURITY_CODE`：高德前端安全密钥，JS API 2.0 推荐配置
- `VITE_AMAP_MAP_STYLE`：高德地图样式，默认即可

## 启动方式

下面是推荐的本地开发启动步骤。

### 1. 启动后端

进入后端目录：

```powershell
cd D:\agent\xhsagent\backend
```

创建虚拟环境：

```powershell
python -m venv .venv
```

激活虚拟环境：

```powershell
.\.venv\Scripts\Activate.ps1
```

安装依赖：

如果你在国内网络环境，推荐直接使用阿里云镜像：

```powershell
python -m pip install -r requirements.txt -i https://mirrors.aliyun.com/pypi/simple/ --trusted-host mirrors.aliyun.com
```

复制环境变量文件：

```powershell
Copy-Item .env.example .env
```

启动 FastAPI：

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

后端启动后：

- 健康检查：[http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- Swagger 文档：[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### 2. 启动前端

打开另一个终端：

```powershell
cd D:\agent\xhsagent\frontend
```

安装依赖：

```powershell
npm install
```

复制环境变量文件：

```powershell
Copy-Item .env.example .env
```

启动前端：

```powershell
npm run dev
```

前端默认地址：

- [http://127.0.0.1:5173](http://127.0.0.1:5173)

## 生产构建

### 前端构建

```powershell
cd D:\agent\xhsagent\frontend
npm run build
```

### 后端运行

```powershell
cd D:\agent\xhsagent\backend
.\.venv\Scripts\Activate.ps1
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 主要接口

### 认证

- `POST /api/v1/auth/register`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`

### 行程

- `GET /api/v1/trips`
- `POST /api/v1/trips/plan`
- `GET /api/v1/trips/{trip_id}`
- `PUT /api/v1/trips/{trip_id}`
- `DELETE /api/v1/trips/{trip_id}`

## Demo 模式说明

即使你没有配置真实的千问和高德 Key，项目依然能运行：

- 行程生成：使用内置城市样例与规则生成
- 地图点位：使用城市中心点 + 稳定偏移生成演示坐标
- 预算：完全可用
- 编辑 / 保存 / 导出：完全可用

这意味着你可以先把项目跑起来做答辩或演示，再补充真实 API。

## 千问接入说明

项目后端使用 DashScope 的 OpenAI 兼容方式调用千问。

核心配置在：

- `backend/.env` 中的 `DASHSCOPE_API_KEY`
- `backend/.env` 中的 `DASHSCOPE_BASE_URL`
- `backend/.env` 中的 `DASHSCOPE_MODEL`

当前默认模型：

- `qwen-plus`

## 高德接入说明

项目采用两层策略：

- 前端地图展示：高德 JavaScript API 2.0
- 实时图层：高德实时交通图层
- 后端路线/地理编码：高德 Web Service API

这样做的优点是：

- 前端可以展示真正的国内地图底图
- 可以叠加实时路况图层
- 配置高德 Web Service Key 后可以增强路线与地理编码质量

需要准备两个配置：

1. `frontend/.env` 中的 `VITE_AMAP_JS_KEY` 与 `VITE_AMAP_SECURITY_CODE`
2. `backend/.env` 中的 `AMAP_WEB_KEY`

注意：

- 前端是高德 JS API Key
- 后端是高德 Web Service Key
- 这两个通常需要分别申请

## 已验证内容

已在本地完成以下验证：

- 前端 `npm run build` 成功
- 高德真实地图组件已接入并支持实时交通图层
- 后端注册接口可用
- 后端登录 / 鉴权可用
- 后端生成行程主链路可用
- 中文目的地输入可正常生成北京坐标

## 说明

如果你要接入真实千问和高德，建议优先准备：

1. DashScope API Key
2. 高德 Web Service Key
3. 自己的 `SECRET_KEY`

## 官方参考

- 千问 DashScope OpenAI 兼容说明：[阿里云官方文档](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- 高德 Web Service 地理编码：[高德官方文档](https://lbs.amap.com/api/webservice/guide/api/georegeo)
- 高德 Web Service 路径规划：[高德官方文档](https://lbs.amap.com/api/webservice/guide/api/direction)

## 页面内接入入口

前端登录后，左侧边栏新增了一个“**大模型接入**”卡片。

你可以直接在页面中填写：

- DashScope API Key
- DashScope Base URL
- DashScope Model
- 高德 Web Key

保存后，后端会把配置写入本地运行时配置文件，无需手动改代码。
=======
# lvyouagent
旅游攻略agent
78f73bcf3ac75a6c14b61fa857a4372aa66224db
