#数据库引擎

#from sqlmodel import create_engine
from config import settings

#engine = create_engine(settings.database_url, echo=True)

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
# 新：异步引擎
async_engine = create_async_engine(settings.database_url, echo=True)
async_session = sessionmaker(async_engine, class_=AsyncSession, expire_on_commit=False)