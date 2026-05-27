#服务层
from sqlmodel import Session
from fastapi import HTTPException
from repositories import user_crud
from auth import hash_password
from repositories import CRUDBase
from models import User

class UserService:
    def __init__(self):
        self.user_crud = CRUDBase(User)

    async def create_user(self, db: Session, username: str, password: str) -> dict:
        # 1. 业务校验：用户名不能重复
        if await user_crud.get_by_username(db, username):
            raise HTTPException(status_code=400, detail="用户名已存在")
        # 2. 处理数据：密码加密
        data = {"username": username, "hashed_password": hash_password(password)}
        # 3. 调用仓储层存入数据库
        return await user_crud.create(db, data)

    async def get_user(self, db: Session, user_id: int):
        user = await user_crud.get(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        return user

    async def get_users(self, db: Session, skip: int = 0, limit: int = 100):
        result = await user_crud.get_multi(db, skip, limit)
        return result.scalar_one_or_none()

    async def update_user(self, db: Session, user_id: int, username: str = None, password: str = None):
        user = await  user_crud.get(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        # 处理数据
        data = {}
        if username is not None:
            data["username"] = username
        if password is not None:
            data["hashed_password"] = hash_password(password)
        if not data:
            raise HTTPException(status_code=400, detail="没有要更新的字段")
        return await user_crud.update(db, user_id, data)
        #return result.scalar_one_or_none()

    async def delete_user(self, db: Session, user_id: int):
        user = await user_crud.get(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        return await user_crud.delete(db, user_id)
         
     
    async def get_user_full(self, db: Session, user_id: int):
        user = await self.user_crud.get_user_with_roles_and_permissions(db, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="用户不存在")
        return user

user_service = UserService()
