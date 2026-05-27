#认证与授权 

from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlmodel import Session, select
from dependencies import get_db
from config import settings
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import  AsyncSession
from models import User, Role
from repositories import user_crud
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(user_id: int, expires_delta: timedelta | None = None) -> str:
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes))
    to_encode = {"sub": str(user_id), "exp": expire}
    return jwt.encode(to_encode, settings.secret_key, algorithm=settings.algorithm)

def decode_access_token(token: str) -> int | None:   # ✅ 返回整数或 None
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        user_id = payload.get("sub")
        if user_id is not None:
            return int(user_id)
        return None
    except JWTError:
        return None

async def authenticate_user(db: Session, username: str, password: str) -> User | None:
    # 从数据库查找用户
    
    user = await user_crud.get_by_username(db, username)
    if not user or not verify_password(password, user.hashed_password):
        return None
    return user

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> User:
    payload = decode_access_token(token)
    user_id = int(payload.get("sub"))
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = user_crud.get(db, user_id)  # 用 get，不是 get_by_username
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

def get_current_admin_user(current_user: User = Depends(get_current_user)) -> User:
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin privileges required")
    return current_user

#-----------------------------------------------------------------------

async def get_current_user_with_roles(
    token: str = Depends(oauth2_scheme), 
    db: AsyncSession = Depends(get_db)
):
    # 1. 验证Token，获取user_id
    user_id = decode_access_token(token)
    if user_id is None:
        raise HTTPException(status_code=401, detail="请先登录")

    # 2. 查询用户，并同时预加载其角色和权限
    stmt = (
        select(User)
        .where(User.id == user_id)
        .options(
            selectinload(User.roles).selectinload(Role.permissions)
        )
    )
    result = await db.execute(stmt)
    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(status_code=401, detail="用户不存在")
    return user

def require_admin(current_user: User = Depends(get_current_user_with_roles)):
    if not (any(role.name == "admin" for role in current_user.roles) or current_user.username == "admin"):
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user