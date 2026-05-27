 通用后台用户权限管理系统 (RBAC)

📖 系统介绍

本系统是一个基于 **FastAPI + SQLModel** 的轻量级用户权限管理系统，实现了完整的 **RBAC（基于角色的访问控制）** 模型。

**核心能力**：
- 用户注册、登录、JWT 认证
- 用户-角色-权限三级管理
- 接口级别的权限控制
- 开箱即用，一键部署

**适用场景**：
- 各类后台管理系统的用户模块基础
- 需要权限管理的 API 服务
- 二次开发的脚手架

---

## 🚀 功能列表

            |模块                          | 功能                             | 接口 |
|:--|:--|:--|
| **用户管理** | 注册、登录、查询、修改、删除 | `/register` `/token` `/users` |
| **角色管理** | 创建、查询、修改、删除角色 | `/roles` |
| **权限管理** | 创建、查询、修改、删除权限 | `/permissions` |
| **角色-权限关联** | 给角色分配/移除权限 | `/roles/{id}/permissions` |
| **用户-角色关联** | 给用户分配/移除角色 | `/users/{id}/roles` |
| **认证与授权** | JWT 登录认证、接口权限校验 | 全局依赖注入 |

---

## 🛠️ 技术栈

| 层级 | 技术 |
|:--|:--|
| **后端框架** | FastAPI |
| **ORM** | SQLModel (基于 SQLAlchemy) |
| **数据库** | SQLite (可切换 PostgreSQL) |
| **认证** | JWT (python-jose) + bcrypt 密码哈希 |
| **异步** | async/await + aiosqlite |
| **架构** | 分层架构 (Router → Service → Repository → Model) |

---

## 📦 快速开始（Docker 一键部署）

### 1. 克隆项目

```bash
git clone [你的仓库地址]
cd rbac-system
```

2. 配置环境变量

复制 .env.example 为 .env，根据需要修改配置：

```bash
cp .env.example .env
```

3. 一键启动

```bash
docker compose up -d
```

4. 访问系统

· API 文档 (Swagger): http://localhost:8000/docs
· API 根路径: http://localhost:8000

5. 默认管理员账号

启动后自动创建管理员账号：

· 用户名: admin
· 密码: admin123

---

🔧 裸机部署

1. 安装依赖

```bash
pip install -r requirements.txt
```

2. 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，修改数据库地址和密钥
```

3. 启动服务

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

---

📚 API 接口文档

启动服务后，访问以下地址查看完整的 Swagger 文档：

```
http://localhost:8000/docs
```

---

🗂️ 项目结构

```text
rbac-system/
├── main.py                 # 应用主入口
├── database.py             # 数据库引擎配置
├── dependencies.py         # 依赖注入（get_db, get_current_user）
├── auth.py                 # JWT 认证工具
├── config.py               # 环境变量配置
├── models/                 # 数据库模型（User, Role, Permission）
├── schemas/                # Pydantic 校验模型
├── repositories/           # 仓储层（封装数据库 CRUD）
├── services/               # 服务层（业务逻辑）
├── routers/                # 路由层（接口定义）
├── Dockerfile              # Docker 镜像构建文件
├── docker-compose.yml      # Docker 一键部署配置
├── requirements.txt        # Python 依赖清单
└── README.md               # 本文件
```

---

👤 作者

· 姓名: [林晞]
· 邮箱: [40154618@qq.com]
· GitHub: [你的 GitHub 地址]

---

📄 许可证

本项目采用 MIT 许可证，可自由使用、修改、分发。

```

---
