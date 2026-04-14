"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     stock_service.py
@Author:   shenfan
@Time:     2026/4/10 15:10
"""
from sqlalchemy.ext.asyncio import AsyncSession
from module_api.v1.entity.do.stock_do import Stock
from module_api.v1.dao.stock_dao import StockDao
from utils.log_util import logger


class StockService:
    """
    管理模块服务层
    """

    @classmethod
    def get_stock_list_query(cls, stock_filter=None):
        """
        获取列表查询对象（用于分页和过滤）
        :param stock_filter: 过滤对象
        :return: 查询对象
        """
        return StockDao.get_stock_list_query(stock_filter)

    @classmethod
    async def get_stock_by_name(cls, db: AsyncSession, name: str) -> Stock:
        return await StockDao.get_stock_by_name(db, name)

    @classmethod
    async def get_stock_by_code(cls, db: AsyncSession, code: str) -> Stock:
        return await StockDao.get_stock_by_code(db, code)

    @classmethod
    async def get_stock_by_id(cls, db: AsyncSession, id: [int, str]) -> Stock:
        return await StockDao.get_stock_by_id(db, id)

    @classmethod
    async def create_stock(cls, db: AsyncSession, stock: Stock) -> Stock:
        try:
            logger.info(f"开始创建股票: code={stock.code}, name={stock.name}")
            created_stock = await StockDao.create_stock(db, stock)
            logger.info(f"股票创建成功: id={created_stock.id}, code={created_stock.code}")
            return created_stock
        except Exception as e:
            logger.error(f"股票创建失败: {e}", exc_info=True)
            raise

    @classmethod
    async def delete_stock(cls, db: AsyncSession, id: [int, str]) -> bool:
        try:
            logger.info(f"开始删除股票: id={id}")
            result = await StockDao.delete_stock(db, id)
            if result:
                logger.info(f"股票删除成功: id={id}")
            else:
                logger.warning(f"股票删除失败: id={id}，股票不存在")
            return result
        except Exception as e:
            logger.error(f"股票删除失败: {e}", exc_info=True)
            raise

    @classmethod
    async def get_all_stocks(cls, db: AsyncSession, stock_filter=None) -> list[Stock]:
        try:
            logger.info("开始获取股票列表")
            stocks = await StockDao.get_all_stocks(db, stock_filter)
            logger.info(f"获取股票列表成功，共{len(stocks)}条")
            return stocks
        except Exception as e:
            logger.error(f"获取股票列表失败: {e}", exc_info=True)
            raise


