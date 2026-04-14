"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_dao.py
@Author:   shenfan
@Time:     2026/3/2 14:49
"""
"""
数据库操作层
"""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from module_api.v1.entity.do.user_do import User
from utils.log_util import logger
from utils.snowflake import snowflake


class UserDao:
    """
    用户管理模块操作层
    """
    @classmethod
    def get_user_list_query(cls, user_filter=None):
        """
        获取用户列表查询对象（用于分页和过滤）
        :param user_filter: 用户过滤器对象
        :return: 查询对象
        """
        query = select(User).where(User.deleted == 0)
        if user_filter:
            query = user_filter.filter(query)
            query = user_filter.sort(query)
        else:
            query = query.order_by(User.create_time.desc())
        return query

    @classmethod
    async def get_user_by_username(cls, db: AsyncSession, username: str) -> User:
        """
        根据用户名查询用户
        :param db: 数据库会话
        :param username: 用户名
        :return: 用户对象
        """
        result = await db.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        return user

    @classmethod
    async def get_user_by_id(cls, db: AsyncSession, id: int) -> User:
        """
        根据用户id查询用户
        :param db: 数据库会话
        :param id: 用户id
        :return: 用户对象
        """
        result = await db.execute(select(User).where(User.id == id))
        user = result.scalar_one_or_none()
        return user

    @classmethod
    async def create_user(cls, db: AsyncSession, user: User) -> User:
        """
        新增用户
        :param db: 数据库会话
        :param user: 用户对象
        :return: 新增的用户对象
        """
        try:
            # 生成雪花ID
            user.id = snowflake.generate_id()
            # 设置创建时间和更新时间
            user.create_time = datetime.now()
            user.update_time = datetime.now()
            # 设置默认值
            user.deleted = 0
            user.actived = 1
            # 添加到数据库
            db.add(user)
            await db.commit()
            await db.refresh(user)
            return user
        except Exception as e:
            await db.rollback()
            logger.error(f"新增用户失败: {e}")
            raise

    @classmethod
    async def delete_user(cls, db: AsyncSession, id: int) -> bool:
        """
        删除用户（软删除）
        :param db: 数据库会话
        :param id: 用户id
        :return: 是否删除成功
        """
        try:
            # 查找用户
            user = await cls.get_user_by_id(db, id)
            if not user:
                return False
            # 软删除：设置deleted为1
            user.deleted = 1
            user.update_time = datetime.now()
            await db.commit()
            return True
        except Exception as e:
            await db.rollback()
            logger.error(f"删除用户失败: {e}")
            raise
    
    @classmethod
    async def get_all_users(cls, db: AsyncSession, user_filter=None) -> list[User]:
        """
        获取所有用户列表
        :param db: 数据库会话
        :param user_filter: 用户过滤器对象
        :return: 用户列表
        """
        try:
            # 获取查询对象
            query = cls.get_user_list_query(user_filter)
            # 执行查询
            result = await db.execute(query)
            # 返回用户列表
            return result.scalars().all()
        except Exception as e:
            logger.error(f"获取用户列表失败: {e}")
            raise


