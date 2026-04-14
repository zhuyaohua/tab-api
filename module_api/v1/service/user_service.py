"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_service.py
@Author:   shenfan
@Time:     2026/3/3 15:06
"""
"""
用户服务层
"""
from sqlalchemy.ext.asyncio import AsyncSession
from module_api.v1.entity.do.user_do import User
from module_api.v1.dao.user_dao import UserDao
from utils.log_util import logger


class UserService:
    """
    用户管理模块服务层
    """
    @classmethod
    def get_user_list_query(cls, user_filter=None):
        """
        获取用户列表查询对象（用于分页和过滤）
        :param user_filter: 用户过滤对象
        :return: 查询对象
        """
        return UserDao.get_user_list_query(user_filter)

    @classmethod
    async def get_user_by_username(cls, db: AsyncSession, username: str) -> User:
        """
        根据用户名查询用户

        :param db: 数据库会话
        :param username: 用户名
        :return: 用户对象
        """
        return await UserDao.get_user_by_username(db, username)

    @classmethod
    async def get_user_by_id(cls, db: AsyncSession, user_id: [int, str]) -> User:
        """
        根据用户ID查询用户

        :param db: 数据库会话
        :param user_id: 用户ID
        :return: 用户对象
        """
        return await UserDao.get_user_by_id(db, user_id)

    @classmethod
    async def create_user(cls, db: AsyncSession, user: User) -> User:
        """
        新增用户

        :param db: 数据库会话
        :param user: 用户对象
        :return: 新增的用户对象
        """
        try:
            created_user = await UserDao.create_user(db, user)
            return created_user
        except Exception as e:
            logger.error(f"用户创建失败: {e}")
            raise

    @classmethod
    async def delete_user(cls, db: AsyncSession, user_id: [int, str]) -> bool:
        """
        删除用户

        :param db: 数据库会话
        :param user_id: 用户ID
        :return: 是否删除成功
        """
        try:
            result = await UserDao.delete_user(db, user_id)
            return result
        except Exception as e:
            logger.error(f"用户删除失败: {e}")
            raise
    
    @classmethod
    async def get_all_users(cls, db: AsyncSession, user_filter=None) -> list[User]:
        """
        获取所有用户列表

        :param db: 数据库会话
        :param user_filter: 用户过滤对象
        :return: 用户列表
        """
        try:
            users = await UserDao.get_all_users(db, user_filter)
            return users
        except Exception as e:
            logger.error(f"获取用户列表失败: {e}")
            raise


