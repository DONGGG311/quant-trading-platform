# 简易量化交易平台

一个基于 **Django + Vue 3** 的全栈量化交易平台，支持行情查看、策略管理、回测分析、模拟交易和风控管理。

> 本项目为个人学习项目，适合量化入门和 Web 全栈开发练习。

---

## 功能模块

| 模块 | 功能 |
|------|------|
| 用户认证 | 注册、登录、JWT 鉴权、个人信息编辑、密码修改 |
| 行情中心 | 股票模糊搜索、历史 K 线图（蜡烛图 + MA 均线 + 成交量）、日期范围筛选 |
| 策略管理 | CRUD 策略参数（双均线交叉 / MACD），前端动态表单切换 |
| 策略回测 | 双均线交叉策略回测，输出收益曲线、买卖信号、夏普比率、最大回撤等指标 |
| 交易中心 | 市价/限价下单、当前持仓（含浮动盈亏）、委托记录（支持撤单）、账户概览 |
| 风控管理 | 最大仓位比例限制、止损规则，下单时实时校验 |

---

## 技术栈

| 层级 | 技术 |
|------|------|
| 后端 | Python 3.10+, Django 4.2, Django REST Framework |
| 认证 | Simple JWT（access / refresh token，支持黑名单） |
| 数据库 | SQLite（开发） / PostgreSQL 15（生产） |
| 异步任务 | Celery + Redis |
| 行情数据 | yfinance（美股）、akshare（A 股） |
| 前端 | Vue 3, Vue Router, Pinia |
| UI | Element Plus |
| 图表 | ECharts（vue-echarts） |
| 容器化 | Docker + Docker Compose |

---

## 项目结构

```
quant-trading-platform/
├── backend/                     # Django 后端
│   ├── apps/
│   │   ├── users/               # 用户认证与管理
│   │   ├── market/              # 行情搜索、价格查询、K线接口
│   │   ├── marketdata/          # 行情数据模型 + 拉取命令 (yfinance/akshare)
│   │   ├── strategy/            # 策略模型 + CRUD
│   │   ├── backtest/            # 回测任务模型 + 引擎调度
│   │   ├── trade/               # 订单 + 持仓 + 账户概览
│   │   └── risk/                # 风控规则
│   ├── common/                  # 通用工具（异常处理、分页、权限）
│   ├── config/                  # Django 配置 + 路由 + Celery
│   ├── strategy_engine/         # 策略回测引擎（双均线交叉）
│   ├── manage.py
│   └── requirements.txt
├── frontend/                    # Vue 3 前端
│   ├── src/
│   │   ├── api/modules/         # axios 接口封装
│   │   ├── views/               # 页面组件
│   │   ├── stores/              # Pinia 状态管理
│   │   ├── router/              # 路由配置 + 导航守卫
│   │   └── layouts/             # 布局组件
│   ├── vite.config.js
│   └── package.json
├── docker-compose.yml           # 一键部署编排
└── .env.example                 # 环境变量模板
```

---

## 快速开始（本地开发）

### 环境要求

- Python 3.10+
- Node.js 18+
- Redis（可选，Celery 使用）

### 1. 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows

# 安装依赖
pip install -r requirements.txt

# 数据库迁移
python manage.py makemigrations --no-input
python manage.py migrate

# 创建超级用户
python manage.py createsuperuser

# 拉取行情数据（可选）
python manage.py fetch_data AAPL
python manage.py fetch_data MSFT
python manage.py fetch_data 600519

# 启动后端（端口 8000）
python manage.py runserver
```

### 2. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器（端口 5173）
npm run dev
```

### 3. 访问

| 地址 | 说明 |
|------|------|
| `http://localhost:5173` | 前端页面 |
| `http://localhost:8000/admin` | Django 管理后台 |
| `http://localhost:8000/api/` | API 接口 |

---

## API 接口总览

### 认证

| 方法 | URL | 说明 |
|------|-----|------|
| POST | `/api/users/register/` | 注册 |
| POST | `/api/users/login/` | 登录（获取 JWT） |
| POST | `/api/users/refresh/` | 刷新 token |
| POST | `/api/users/logout/` | 登出（token 黑名单） |
| GET  | `/api/users/me/` | 当前用户信息 |

### 用户

| 方法 | URL | 说明 |
|------|-----|------|
| GET  | `/api/user/profile/` | 个人信息 |
| PUT/PATCH | `/api/user/profile/update/` | 修改用户名/邮箱 |
| POST | `/api/user/change_password/` | 修改密码 |

### 行情

| 方法 | URL | 说明 |
|------|-----|------|
| GET  | `/api/market/stocks/` | 股票列表（支持 ?search= 模糊搜索） |
| GET  | `/api/market/prices/` | 历史价格（?symbol= &start_date= &end_date=） |

### 策略

| 方法 | URL | 说明 |
|------|-----|------|
| GET  | `/api/strategies/` | 策略列表 |
| POST | `/api/strategies/` | 创建策略 |
| PUT  | `/api/strategies/{id}/` | 更新策略 |
| DELETE | `/api/strategies/{id}/` | 删除策略 |
| POST | `/api/strategies/backtest/` | 运行回测 |

### 交易

| 方法 | URL | 说明 |
|------|-----|------|
| POST | `/api/trade/orders/place/` | 下单（市价/限价，自动风控校验） |
| GET  | `/api/trade/orders/` | 委托记录 |
| PATCH | `/api/trade/orders/{id}/` | 撤单 |
| GET  | `/api/trade/positions/` | 持仓列表 |
| GET  | `/api/trade/account/` | 账户概览（总资产、盈亏、可用资金） |

### 风控

| 方法 | URL | 说明 |
|------|-----|------|
| GET  | `/api/risk/rules/` | 风控规则列表 |
| POST | `/api/risk/rules/` | 新增规则 |
| DELETE | `/api/risk/rules/{id}/` | 删除规则 |

---

## 风控规则说明

| 规则类型 | 字段值 | 示例 | 说明 |
|----------|--------|------|------|
| `max_position_percent` | Float | 0.2 | 单只股票不超过总资产的 20%，下单时实时拦截 |
| `stop_loss_percent` | Float | 0.05 | 浮亏达 5% 触发止损信号，需配合定时监控 |

---

## Docker 部署

```bash
# 复制环境变量
cp .env.example .env
# 编辑 .env 填入 SECRET_KEY 等敏感信息

# 启动所有服务
docker-compose up -d

# 创建管理员
docker exec -it quant_backend python manage.py createsuperuser
```

服务列表：

| 容器 | 端口 | 说明 |
|------|------|------|
| `quant_backend` | 8000 | Django (Gunicorn) |
| `quant_frontend` | 80 | Vue 静态文件 (Nginx) |
| `quant_celery` | - | 异步任务 |
| `quant_redis` | 6379 | 缓存 / 消息队列 |
| `quant_db` | 5432 | PostgreSQL 15 |

---

## 行情数据拉取

通过 Django 管理命令拉取股票数据：

```bash
# 美股（yfinance）
python manage.py fetch_data AAPL
python manage.py fetch_data MSFT GOOGL TSLA

# A 股（akshare）
python manage.py fetch_data 600519
python manage.py fetch_data 000001 000858

# 指定日期范围
python manage.py fetch_data AAPL --start 2024-01-01 --end 2024-12-31
```

---

## 策略回测示例

```json
POST /api/strategies/backtest/

{
  "data": [
    {"date": "2024-01-02", "open": 186.15, "high": 188.45, "low": 184.26, "close": 185.69, "volume": 48251800},
    ...
  ],
  "initial_capital": 100000,
  "commission_rate": 0.0003,
  "short_period": 5,
  "long_period": 20
}
```

返回：总收益、年化收益、夏普比率、最大回撤、胜率、买卖信号点等。

---

## 开发计划

- [x] 用户认证与信息管理
- [x] 行情搜索与 K 线可视化
- [x] 策略 CRUD 与参数管理
- [x] 双均线交叉回测引擎
- [x] 模拟下单、持仓与委托
- [x] 风控规则与实时拦截
- [ ] MACD 策略回测
- [ ] 止损自动监控（Celery 定时任务）
- [ ] 回测结果持久化与对比
- [ ] 实盘接口对接

---

## License

MIT
