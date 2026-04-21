"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_stock_dao.py
@Author:   shenfan
@Time:     2026/4/20 16:08
"""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from module_api.v1.entity.do.user_stock_do import UserStock
from utils.log_util import logger
from utils.snowflake import snowflake


class UserStockDao:
    """
    模块操作层
    """
    @classmethod
    def get_user_stock_list_query(cls, stock_filter=None):
        """
        获取股票列表查询对象（用于分页和过滤）
        :param stock_filter: 用户过滤器对象
        :return: 查询对象
        """
        query = select(UserStock).where(UserStock.deleted == 0)
        if stock_filter:
            query = stock_filter.filter(query)
            query = stock_filter.sort(query)
        else:
            query = query.order_by(UserStock.create_time.desc())
        return query

    @classmethod
    async def get_user_stocks(cls, db: AsyncSession, user_id: str) -> list[UserStock]:
        """
        获取用户关联的股票
        :param db: 数据库会话
        :param user_id: 用户ID
        :return: 用户关联的股票列表
        """
        try:
            query = select(UserStock).where(UserStock.user_id == user_id, UserStock.deleted == 0)
            result = await db.execute(query)
            return result.scalars().all()
        except Exception as e:
            logger.error(f"获取用户关联股票失败: {e}", exc_info=True)
            raise

    @classmethod
    async def create_user_stock(cls, db: AsyncSession, user_stock: UserStock) -> UserStock:
        """
        创建用户股票关联
        :param db: 数据库会话
        :param user_stock: 用户股票关联对象
        :return: 创建的用户股票关联对象
        """
        try:
            # 生成雪花ID
            user_stock.id = snowflake.generate_id()
            # 设置创建时间和更新时间
            user_stock.create_time = datetime.now()
            user_stock.update_time = datetime.now()
            # 设置默认值
            user_stock.deleted = 0
            # 添加到数据库
            db.add(user_stock)
            await db.commit()
            await db.refresh(user_stock)
            return user_stock
        except Exception as e:
            await db.rollback()
            logger.error(f"创建用户股票关联失败: {e}", exc_info=True)
            raise

    @classmethod
    async def delete_user_stock(cls, db: AsyncSession, user_id: str, stock_id: str) -> bool:
        """
        删除用户股票关联
        :param db: 数据库会话
        :param user_id: 用户ID
        :param stock_id: 股票ID
        :return: 是否删除成功
        """
        try:
            query = select(UserStock).where(UserStock.user_id == user_id, UserStock.stock_id == stock_id, UserStock.deleted == 0)
            result = await db.execute(query)
            user_stock = result.scalar_one_or_none()
            if not user_stock:
                return False
            # 软删除
            user_stock.deleted = 1
            user_stock.update_time = datetime.now()
            await db.commit()
            return True
        except Exception as e:
            await db.rollback()
            logger.error(f"删除用户股票关联失败: {e}", exc_info=True)
            raise