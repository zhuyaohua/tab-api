"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     akshare_util.py
@Author:   shenfan
@Time:     2026/3/26 17:21
"""
import akshare
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from module_api.v1.entity.do.stock_do import Stock
from module_api.v1.dao.stock_dao import StockDao
from utils.log_util import logger


def get_stock_base_info():
    """
    获取A股股票基本信息
    :return: 股票信息列表
    """
    try:
        logger.info("开始获取A股股票基本信息")
        # 使用akshare获取A股股票代码和名称
        stock_info = akshare.stock_info_a_code_name()
        logger.info(f"成功获取股票数据，共{len(stock_info)}条")
        return stock_info
    except Exception as e:
        logger.error(f"获取股票数据失败: {e}", exc_info=True)
        return None


async def update_stock_data(db: AsyncSession):
    """
    更新股票数据到数据库
    :param db: 数据库会话
    :return: 更新结果
    """
    try:
        logger.info("开始更新股票数据到数据库")
        # 获取股票数据
        stock_info = get_stock_base_info()
        if stock_info is None:
            logger.warning("没有获取到股票数据，更新失败")
            return False

        # 增量更新逻辑
        updated_count = 0
        inserted_count = 0
        total_count = len(stock_info)

        logger.info(f"开始处理{total_count}条股票数据")

        for index, row in stock_info.iterrows():
            code = row['code']
            name = row['name']

            # 检查股票是否已存在
            existing_stock = await StockDao.get_stock_by_code(db, code)
            if existing_stock:
                # 只有当股票名称变化时才更新
                if existing_stock.name != name:
                    existing_stock.name = name
                    existing_stock.update_time = datetime.now()
                    updated_count += 1
                    logger.debug(f"更新股票: code={code}, 旧名称={existing_stock.name}, 新名称={name}")
            else:
                # 插入新股票
                new_stock = Stock(
                    code=code,
                    name=name
                )
                await StockDao.create_stock(db, new_stock)
                inserted_count += 1
                logger.debug(f"新增股票: code={code}, name={name}")

        logger.info(f"股票数据更新完成，共处理{total_count}条，新增{inserted_count}条，更新{updated_count}条")
        return True
    except Exception as e:
        logger.error(f"更新股票数据失败: {e}", exc_info=True)
        await db.rollback()
        return False
