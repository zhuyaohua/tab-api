"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     stock_dao.py
@Author:   shenfan
@Time:     2026/4/10 14:37
"""
"""
数据库操作层
"""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from module_api.v1.entity.do.stock_do import Stock
from utils.log_util import logger
from utils.snowflake import snowflake


class StockDao:
    """
    股票管理模块操作层
    """
    @classmethod
    def get_stock_list_query(cls, stock_filter=None):
        """
        获取股票列表查询对象（用于分页和过滤）
        :param stock_filter: 用户过滤器对象
        :return: 查询对象
        """
        query = select(Stock).where(Stock.deleted == 0)
        if stock_filter:
            query = stock_filter.filter(query)
            query = stock_filter.sort(query)
        else:
            query = query.order_by(Stock.create_time.desc())
        return query

    @classmethod
    async def get_stock_by_name(cls, db: AsyncSession, name: str) -> Stock:
        """
        根据股票名查询
        :param db: 数据库会话
        :param name: 股票名
        :return: 股票对象
        """
        result = await db.execute(select(Stock).where(Stock.name == name))
        stock = result.scalar_one_or_none()
        return stock

    @classmethod
    async def get_stock_by_code(cls, db: AsyncSession, code: str) -> Stock:
        """
        根据股票码查询
        :param db: 数据库会话
        :param code: 股票代码
        :return: 股票对象
        """
        result = await db.execute(select(Stock).where(Stock.code == code))
        stock = result.scalar_one_or_none()
        return stock

    @classmethod
    async def get_stock_by_id(cls, db: AsyncSession, id: int) -> Stock:
        """
        根据id查询股票
        :param db: 数据库会话
        :param id: id
        :return: 股票对象
        """
        result = await db.execute(select(Stock).where(Stock.id == id))
        stock = result.scalar_one_or_none()
        return stock

    @classmethod
    async def create_stock(cls, db: AsyncSession, stock: Stock) -> Stock:
        try:
            # 生成雪花ID
            stock.id = snowflake.generate_id()
            # 设置创建时间和更新时间
            stock.create_time = datetime.now()
            stock.update_time = datetime.now()
            # 设置默认值
            stock.deleted = 0
            # 添加到数据库
            db.add(stock)
            await db.commit()
            await db.refresh(stock)
            return stock
        except Exception as e:
            await db.rollback()
            logger.error(f"新增股票失败: {e}", exc_info=True)
            raise

    @classmethod
    async def delete_stock(cls, db: AsyncSession, id: int) -> bool:
        """
        删除（软删除）
        :param db: 数据库会话
        :param id: 股票id
        :return: 是否删除成功
        """
        try:
            # 查找股票
            stock = await cls.get_stock_by_id(db, id)
            if not stock:
                return False
            # 软删除：设置deleted为1
            stock.deleted = 1
            stock.update_time = datetime.now()
            await db.commit()
            return True
        except Exception as e:
            await db.rollback()
            logger.error(f"删除股票失败: {e}", exc_info=True)
            raise

    @classmethod
    async def get_all_stocks(cls, db: AsyncSession, stock_filter=None) -> list[Stock]:
        """
        获取所有股票列表
        :param db: 数据库会话
        :param stock_filter: 股票过滤器对象
        :return: 股票列表
        """
        try:
            # 获取查询对象
            query = cls.get_stock_list_query(stock_filter)
            # 执行查询
            result = await db.execute(query)
            # 返回股票列表
            return result.scalars().all()
        except Exception as e:
            logger.error(f"获取股票列表失败: {e}", exc_info=True)
            raise


