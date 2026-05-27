# routers/users.py
from fastapi import APIRouter, Depends, HTTPException
from auth import require_admin
from repositories import role_crud
from schemas import RoleCreate, RoleUpdate, RoleRead
from dependencies import get_db
from sqlmodel import Session, select
from models import User, Role, UserRoleLink
from logger import logger

router = APIRouter(prefix="/perms", tags=["用户职位管理"])

# 分配角色（仅管理员可操作，这里简单判断当前用户是否为admin）
@router.post("/{user_id}/roles/{role_id}")
async def assign_role(
    user_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):

    user = await db.get(User, user_id)
    role = await db.get(Role, role_id)
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if not role:
        raise HTTPException(status_code=404, detail="角色不存在")

    # 检查是否已经分配
    existing = (await db.execute(
        select(UserRoleLink).where(
            UserRoleLink.user_id == user_id,
            UserRoleLink.role_id == role_id
        )
    )).scalar_one_or_none() 
    if existing:
        raise HTTPException(status_code=400, detail="该角色已分配给此用户")

    link = UserRoleLink(user_id=user_id, role_id=role_id)
    db.add(link)
    await db.commit()
    await db.refresh(link)
    logger.warning(f"职务分配成功{user_id}职务{role_id}执行人{current_user.id}")
    return {"msg": "职务分配成功"}

# 移除 权限
@router.delete("/{user_id}/roles/{role_id}")
async def remove_role(
    user_id: int,
    role_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):

    link = (await db.execute(
        select(UserRoleLink).where(
            UserRoleLink.user_id == user_id,
            UserRoleLink.role_id == role_id
        )
    )).scalar_one_or_none() 
    if not link:
        raise HTTPException(status_code=404, detail="该用户未分配此角色")
    db.delete(link)
    await db.commit()
    logger.warning(f"职务移除成功{user_id}职务{role_id}执行人{current_user.id}")
    return {"msg": "职务已移除"}


#======================用户 CRUD 接口========================
# 创建
@router.post("/", response_model=RoleRead)
async def create_user(user: RoleCreate, db: Session = Depends(get_db)):
    return await role_crud.create(db, user.model_dump())

# 查询单个
@router.get("/{user_id}", response_model=RoleRead)
async def get_user(user_id: int, db: Session = Depends(get_db)):
    return await role_crud.get(db, user_id)

# 分页查询列表
@router.get("/")
async def get_users(page: int = 1, page_size: int = 10, db: Session = Depends(get_db)):
    return await role_crud.get_multi(db, page=page, page_size=page_size)

# 修改
@router.put("/{user_id}", response_model=RoleRead)
async def update_user(
    user_id: int, user: RoleUpdate, 
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)): 
    logger.warning(f"职务修改成功{user_id}职务{user}执行人{current_user.id}") 
    return await role_crud.update(db, user_id, user. model_dump(exclude_unset=True))
    

# 删除用户
@router.delete("/{user_id}")
async def delete_user(
    user_id: int, db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)):
    if user_id == current_user.id:
        raise HTTPException(status_code=403, detail="管理员无法删除自己")
    await role_crud.delete(db, user_id)
    logger.warning(f"职务删除成功{user_id}执行人{current_user.id}") 
    return {"msg": "删除成功"}

