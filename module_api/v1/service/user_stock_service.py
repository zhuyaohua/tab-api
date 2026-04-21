"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_stock_service.py
@Author:   shenfan
@Time:     2026/4/20 11:30
"""
from sqlalchemy.ext.asyncio import AsyncSession
from module_api.v1.entity.do.user_stock_do import UserStock
from module_api.v1.dao.user_stock_dao import UserStockDao
from module_api.v1.dao.stock_dao import StockDao
from utils.log_util import logger


class UserStockService:
    """
    用户股票关联服务层
    """

    @classmethod
    async def get_user_stocks(cls, db: AsyncSession, user_id: str):
        """
        获取用户关联的股票
        :param db: 数据库会话
        :param user_id: 用户ID
        :return: 用户关联的股票列表
        """
        try:
            logger.info(f"开始获取用户关联的股票: user_id={user_id}")
            user_stocks = await UserStockDao.get_user_stocks(db, user_id)
            logger.info(f"获取用户关联的股票成功，共{len(user_stocks)}条")
            
            # 获取股票详情
            stocks = []
            for user_stock in user_stocks:
                stock = await StockDao.get_stock_by_id(db, user_stock.stock_id)
                if stock:
                    stocks.append(stock)
            
            return stocks
        except Exception as e:
            logger.error(f"获取用户关联的股票失败: {e}", exc_info=True)
            raise

    @classmethod
    async def add_user_stock(cls, db: AsyncSession, user_id: str, stock_id: str):
        """
        添加用户股票关联
        :param db: 数据库会话
        :param user_id: 用户ID
        :param stock_id: 股票ID
        :return: 创建的用户股票关联对象
        """
        try:
            logger.info(f"开始添加用户股票关联: user_id={user_id}, stock_id={stock_id}")
            
            # 检查股票是否存在
            stock = await StockDao.get_stock_by_id(db, stock_id)
            if not stock:
                logger.warning(f"股票不存在: stock_id={stock_id}")
                return None
            
            # 创建用户股票关联
            user_stock = UserStock(
                user_id=user_id,
                stock_id=stock_id
            )
            
            created_user_stock = await UserStockDao.create_user_stock(db, user_stock)
            logger.info(f"添加用户股票关联成功: id={created_user_stock.id}")
            return created_user_stock
        except Exception as e:
            logger.error(f"添加用户股票关联失败: {e}", exc_info=True)
            raise

    @classmethod
    async def remove_user_stock(cls, db: AsyncSession, user_id: str, stock_id: str):
        """
        移除用户股票关联
        :param db: 数据库会话
        :param user_id: 用户ID
        :param stock_id: 股票ID
        :return: 是否移除成功
        """
        try:
            logger.info(f"开始移除用户股票关联: user_id={user_id}, stock_id={stock_id}")
            result = await UserStockDao.delete_user_stock(db, user_id, stock_id)
            if result:
                logger.info("移除用户股票关联成功")
            else:
                logger.warning("用户股票关联不存在")
            return result
        except Exception as e:
            logger.error(f"移除用户股票关联失败: {e}", exc_info=True)
            raise
