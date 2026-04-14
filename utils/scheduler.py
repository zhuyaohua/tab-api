"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     scheduler.py
@Author:   shenfan
@Time:     2026/4/14 11:00
"""
import asyncio
import schedule
import time
from config.get_db import get_db
from utils.akshare_util import update_stock_data
from utils.log_util import logger


async def job():
    """
    定时任务：更新股票数据
    """
    logger.info("开始执行股票数据更新任务")
    try:
        async for db in get_db():
            result = await update_stock_data(db)
            if result:
                logger.info("股票数据更新任务执行成功")
            else:
                logger.warning("股票数据更新任务执行失败")
            break
    except Exception as e:
        logger.error(f"执行定时任务失败: {e}", exc_info=True)


def run_scheduler():
    """
    运行定时任务调度器
    """
    try:
        # 每天9点25分执行任务
        schedule.every().day.at("09:25").do(lambda: asyncio.run(job()))
        
        logger.info("定时任务调度器已启动，每天9:25执行股票数据更新")
        
        # 运行调度器
        while True:
            schedule.run_pending()
            time.sleep(60)  # 每分钟检查一次
    except Exception as e:
        logger.error(f"定时任务调度器运行失败: {e}", exc_info=True)


if __name__ == "__main__":
    run_scheduler()
