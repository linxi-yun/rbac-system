#仓储层
from typing import Generic, TypeVar, Optional, Dict, Any
from sqlmodel import Session, select, func
from schemas import UserCreate, UserUpdate, RoleCreate, RoleUpdate, PermissionCreate, PermissionUpdate
from models import User, Role, Permission  # 你的数据库模型
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
# 泛型占位符
ModelType = TypeVar("ModelType")  # 代表任意数据库模型
CreateSchemaType = TypeVar("CreateSchemaType")  # 代表创建时的校验模型
UpdateSchemaType = TypeVar("UpdateSchemaType")  # 代表更新时的校验模型

class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model):
        self.model = model  # 这个类伺候哪张表

    async def create(self, db: Session, data: dict) -> ModelType:
        db_obj = self.model(**data)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def get(self, db: Session, id: int) -> Optional[ModelType]:
        return await db.get(self.model, id)
    
    async def get_multi(
        self, db: Session, *, page: int = 1, page_size: int = 10
    ) -> Dict[str, Any]:
        # 计算总数
        total = (await db.execute(select(func.count()).select_from(self.model))).scalar_one_or_none()
        
        # 计算分页
        offset = (page - 1) * page_size
        items = (await db.execute(select(self.model).offset(offset).limit(page_size))).scalars().all()
        
        # 计算总页数
        total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": total_pages
        }
    
    async def get_by_username(self, db: Session, username: str) -> User | None:
        result = await db.execute(select(self.model).where(self.model.username == username))
        return result.scalar_one_or_none()

    async def update(self, db: Session, id: int, data: dict) -> Optional[ModelType]:
        db_obj = await self.get(db, id)
        if not db_obj:
            return None
        for key, value in data.items():
            setattr(db_obj, key, value)
        db.add(db_obj)
        await db.commit()
        await db.refresh(db_obj)
        return db_obj

    async def delete(self, db: Session, id: int) -> Optional[ModelType]:
        db_obj = await self.get(db, id)
        if db_obj:
            db.delete(db_obj)
            await db.commit()
        return db_obj
    
    async def get_user_with_roles_and_permissions(self, db: AsyncSession, user_id: int):
        # 一条查询，预加载 roles 和每个 role 的 permissions
        stmt = (
            select(User)
            .where(User.id == user_id)
            .options(
                selectinload(User.roles).selectinload(Role.permissions)
            )
        )
        result = await db.execute(stmt)
        user = result.scalar_one_or_none()
        return user
#     · selectinload(User.roles)：告诉 SQLAlchemy 把 User 关联的 roles 一并查询出来。
# · .selectinload(Role.permissions)：继续告诉 SQLAlchemy，对于每个 Role，把它的 permissions 也一并查出来。
# · 这样只需要一次 await db.execute()，就把三层数据全拿到手。之后 user.roles 和 role.permissions 都可以直接访问，不会再触发任何数据库查询。
user_crud = CRUDBase[User, UserCreate, UserUpdate](User)
role_crud = CRUDBase[Role, RoleCreate, RoleUpdate](Role)
permission_crud = CRUDBase[Permission, PermissionCreate, PermissionUpdate](Permission)
