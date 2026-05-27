#路由层

from fastapi import APIRouter, Depends
from sqlmodel import Session
from dependencies import get_db
from schemas import UserCreate, UserRead, UserUpdate
from services import user_service
from auth import require_admin
from models import User
from sqlalchemy.ext.asyncio import AsyncSession
from repositories import user_crud
from logger import logger

router = APIRouter(prefix="/users", tags=["用户管理"])

#增加用户
@router.post("/", response_model=UserRead)
async def create_user(user_in: UserCreate, db: AsyncSession = Depends(get_db)):
    return await user_service.create_user(db, user_in.username, user_in.password)

#查找所有
@router.get("/")
async def get_users(page: int = 1, page_size: int = 10, db: Session = Depends(get_db)):
    return await user_crud.get_multi(db, page=page, page_size=page_size)


#查找单一
@router.get("/{user_id}", response_model=UserRead)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    return await user_service.get_user(db, user_id)

#修改用户
@router.put("/{user_id}", response_model=UserRead)
async def update_user(user_id: int, user_in: UserUpdate, db: Session = Depends(get_db), 
                current_user: User = Depends(require_admin)):
    return await user_service.update_user(db, user_id, user_in.username, user_in.password)

#删除用户
@router.delete("/{user_id}")
async def delete_user(user_id: int, db: Session = Depends(get_db), 
                current_user: User = Depends(require_admin)):
    await user_service.delete_user(db, user_id)
    logger.warning(f"用户被删除{user_id}执行人{current_user.id}")
    return {"msg": "删除成功"}

# routers/__init__.py
from schemas import UserWithRoles
@router.get("/users/{user_id}/full", response_model=UserWithRoles)
async def get_user_full(user_id: int, db: Session = Depends(get_db)):
    return await user_service.get_user_full(db, user_id)