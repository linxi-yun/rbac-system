from sqlmodel import SQLModel, Session
from dependencies import get_db
from auth import create_access_token, authenticate_user, hash_password
from fastapi import HTTPException,FastAPI, Depends
from database import async_engine, async_session
from routers import router as auth_router
from fastapi.security import OAuth2PasswordRequestForm
from routers import roles, perms
from models import User, Role, Permission  # 导入模型以便创建表
from config import settings
from logger import logger



app = FastAPI(debug=settings.debug, title="用户认证授权系统")



@app.get("/info")
def info():
    logger.info(f"成功获取，进入启动程序。")
    return {
        "app_name": settings.app_title,
        "database_url": settings.database_url,
    }

app.include_router(auth_router)
app.include_router(perms.router)
app.include_router(roles.router)

@app.on_event("startup")
async def startup():
    # 1. 建表（同步操作用 run_sync 包一下）
    logger.info(f"系统启动中...")
    async with async_engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
        logger.info(f"系统启动完成。")

    # 2. 创建管理员账号（直接用异步会话）
    async with async_session() as db:
        # 检查管理员是否已存在
        from sqlmodel import select
        result = await db.execute(select(User).where(User.username == "admin"))
        admin = result.scalar_one_or_none()
        
        if not admin:
            admin_user = User(
                username="admin",
                hashed_password=hash_password("admin123"),
                role="admin"
            )
            db.add(admin_user)
            await db.commit()
            logger.info(f"管理员账号已创建")
        else:
            logger.info(f"管理员账号已存在")

        admin_role = await db.execute(select(Role).where(Role.name == "admin"))
        if not admin_role:
            admin_role = Role(name="admin", description="Administrator")
            db.add(admin_role)
            await db.commit()
        Permission_user = await db.execute(select(Permission).where(Permission.name == "admin"))
        if not Permission_user:
            Permission_user = Permission(name="admin", code="Administrator")
            db.add(Permission_user)
            await db.commit()

@app.post("/token", tags=["认证登录"])
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = await authenticate_user(db, form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    access_token = create_access_token(user.id)
    logger.info(f"用户登录成功{user.id}")
    return {"access_token": access_token, "token_type": "bearer"}

