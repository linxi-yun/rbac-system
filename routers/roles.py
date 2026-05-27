from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from models import Role, Permission, RolePermissionLink, User
from dependencies import get_db
from auth import require_admin
from schemas import PermissionRead, PermissionCreate, PermissionUpdate
from repositories import permission_crud
from logger import logger

router = APIRouter(prefix="/roles", tags=["职位权限管理"])

@router.post("/{role_id}/permissions/{permission_id}")
async def assign_permission(
    role_id: int,
    permission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):

    role = await db.get(Role, role_id)
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")
    permission = await db.get(Permission, permission_id)
    if not permission:
        raise HTTPException(status_code=404, detail="权限不存在")

    # 检查是否已经分配过
    existing = (await db.execute(
        select(RolePermissionLink).where(
            RolePermissionLink.role_id == role_id,
            RolePermissionLink.permission_id == permission_id
        )
    )).scalar_one_or_none() 

    if existing:
        raise HTTPException(status_code=400, detail="权限已分配给该角色")

    link = RolePermissionLink(role_id=role_id, permission_id=permission_id)
    db.add(link)
    await db.commit()
    await db.refresh(link)
    logger.warning(f"职务权限分配成功{role_id}权限{permission_id}执行人{current_user.id}") 
    return {"msg": "权限分配成功"}

@router.delete("/{role_id}/permissions/{permission_id}")
async def remove_permission(
    role_id: int,
    permission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):  

    link = (await db.execute(
        select(RolePermissionLink).where(
            RolePermissionLink.role_id == role_id,
            RolePermissionLink.permission_id == permission_id
        )
    )).scalar_one_or_none() 
    if not link:
        raise HTTPException(status_code=404, detail="该角色未分配此权限")
    db.delete(link)
    await db.commit()
    await db.refresh(link)
    logger.warning(f"职务权限删除成功{role_id}权限{permission_id}执行人{current_user.id}")
    return {"msg": "权限已移除"}

#======================用户 CRUD 接口========================
# 创建
@router.post("/", response_model=PermissionRead)
async def create_user(user: PermissionCreate, db: Session = Depends(get_db)):
    return await permission_crud.create(db, user.model_dump(exclude_unset=True)) # ✅ 转成字典，只包含前端传了的字段

# 查询单个
@router.get("/{user_id}", response_model=PermissionRead)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    return await permission_crud.get(db, user_id)

# 分页查询列表
@router.get("/")
async def get_users(page: int = 1, page_size: int = 10, db: Session = Depends(get_db)):
    return await permission_crud.get_multi(db, page=page, page_size=page_size)

# 修改
@router.put("/{user_id}", response_model=PermissionRead)
async def update_user(
    user_id: int, user: PermissionUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)):  
    logger.warning(f"职务权限修改成功{user_id}执行人{current_user.id}")
    return await permission_crud.update(db, user_id, user. model_dump(exclude_unset=True))

# 删除用户
@router.delete("/{user_id}")
async def delete_user(
    user_id: int, db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)):
    if user_id == current_user.id:
        raise HTTPException(status_code=403, detail="管理员无法删除自己")
    await permission_crud.delete(db, user_id)
    logger.warning(f"职务权限删除成功{user_id}执行人{current_user.id}")
    return {"msg": "删除成功"}
