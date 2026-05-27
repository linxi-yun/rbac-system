# #数据库模型
from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime

    # 角色用户关联表
class UserRoleLink(SQLModel, table=True):
    __tablename__ = "user_role_links"
    user_id: int = Field(foreign_key="users.id", primary_key=True)
    role_id: int = Field(foreign_key="roles.id", primary_key=True)

#角色权限关联表
class RolePermissionLink(SQLModel, table=True):
    __tablename__ = "role_permission_links"
    role_id: int = Field(foreign_key="roles.id", primary_key=True)
    permission_id: int = Field(foreign_key="permissions.id", primary_key=True)

# #这两个中间表的唯一作用就是连接两张表。它们本身不需要增删改查逻辑，你现有的 CRUDBase 
# 已经能直接操作它们。需要时，在 repositories/__init__.py 里加一行：

# ```python
# user_role_link_repo = CRUDBase(UserRoleLink)
# role_permission_link_repo = CRUDBase(RolePermissionLink)

# --------个人信息管理模型---------------------------------------
#用户表
class User(SQLModel, table=True):
    __tablename__ = "users"
    id: Optional[int] = Field(default=None, primary_key=True)
    username: str = Field(unique=True, index=True)
    hashed_password: str
    role: str = Field(default="user")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    # 多对多：用户 ↔ 职位
    roles: List["Role"] = Relationship(back_populates="users", link_model=UserRoleLink)

#职位表
class Role(SQLModel, table=True):
    __tablename__ = "roles"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)
    description: Optional[str] = None
    # 多对多：职位 ↔ 用户
    users: List[User] = Relationship(back_populates="roles", link_model=UserRoleLink)
    # 多对多：职位 ↔ 权限
    permissions: List["Permission"] = Relationship(back_populates="roles", link_model=RolePermissionLink)

# 权限表
class Permission(SQLModel, table=True):
    __tablename__ = "permissions"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(unique=True, index=True)
    code: str = Field(unique=True, index=True)
    description: Optional[str] = None
    # 多对多：权限 ↔ 职位
    roles: List[Role] = Relationship(back_populates="permissions", link_model=RolePermissionLink)

#---------------------------------------------------

