"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     get_db.py
@Author:   shenfan
@Time:     2026/1/22 11:11
"""
from config.database import async_engine, AsyncSessionLocal, Base
from utils.log_util import logger
import config.models


async def get_db():
    """
    请求处理完毕后关闭当前连接，不同请求使用不同连接
    :return:
    """
    async with AsyncSessionLocal() as current_db:
        yield current_db


async def init_create_table():
    """
    应用启动时初始化数据库连接
    :return:
    """
    # 启动时初始化数据库连接
    logger.info("初始化数据库连接...")
    # 使用异步上下文管理器创建数据库连接，并创建所有定义的表
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("数据库连接成功")
