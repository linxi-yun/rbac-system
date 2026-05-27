#校验模型
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class UserCreate(BaseModel):
    username: str = Field(min_length=1, description="用户名")
    password: str = Field(min_length=1, description="密码")

class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, description="用户名")
    password: Optional[str] = Field(None, description="新密码")

class UserRead(BaseModel):
    id: int
    username: str
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
#
class RoleRead(BaseModel):
    id: int
    name: str
    description: str

    class Config:
        from_attributes = True

class RoleCreate(BaseModel):
    name: str
    description: str = ""

class RoleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None

#
class PermissionRead(BaseModel):
    id: int
    name: str
    code: str

class PermissionCreate(BaseModel):
    name: str
    code: str

class PermissionUpdate(BaseModel):
    name: Optional[str] = None
    code: Optional[str] = None

# ==============================

# schemas/__init__.py

class PermissionBrief(BaseModel):
    id: int
    name: str
    code: str
    description: Optional[str]

    class Config:
        from_attributes = True

class RoleWithPermissions(BaseModel):
    id: int
    name: str
    description: Optional[str]
    permissions: List[PermissionBrief]

    class Config:
        from_attributes = True

class UserWithRoles(BaseModel):
    id: int
    username: str
    roles: List[RoleWithPermissions]

    class Config:
        from_attributes = True