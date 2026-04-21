"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     tushare_util.py
@Author:   shenfan
@Time:     2026/4/17 15:30
"""
from config.env import TuSharConfig
import tushare
import asyncio
from concurrent.futures import ThreadPoolExecutor
from sqlalchemy.ext.asyncio import AsyncSession
from module_api.v1.entity.do.stock_do import Stock
from module_api.v1.dao.stock_dao import StockDao
from datetime import datetime
from utils.log_util import logger
from fastapi_cache import FastAPICache
import threading
import pickle


class StockService:
    """股票服务类"""

    def __init__(self):
        self.executor = ThreadPoolExecutor(max_workers=5)
        self.fields = TuSharConfig.fields
        self.token = TuSharConfig.tushare_token
        self.pro = tushare.pro_api(self.token)
        self.cache_key = "stock_list"
        self.cache_expire = 18000  # 缓存有效期5小时
        self.api_lock = threading.Lock()  # 线程锁，确保只有一个线程调用API

    async def _run(self, func, *args):
        """在线程池中运行同步函数"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self.executor, func, *args)

    def _fetch_list_sync(self):
        try:
            # 使用线程锁确保只有一个线程调用API
            with self.api_lock:
                logger.info("开始获取股票数据")
                try:
                    df = self.pro.stock_basic(fields=self.fields)
                    logger.info(f"成功获取股票数据，共{len(df)}条数据")

                    if df.empty:
                        logger.warning("获取股票数据为空")
                        raise ValueError("股票数据为空")
                    return df
                except Exception as api_error:
                    logger.error(f"tushare API调用失败: {api_error}", exc_info=True)
        except Exception as e:
            logger.error(f"获取股票列表失败: {e}", exc_info=True)
            raise

    async def get_stock_list(self):
        # 尝试从缓存获取
        try:
            backend = FastAPICache.get_backend()
            if backend:
                cached_data = await backend.get(self.cache_key)
                if cached_data:
                    try:
                        # 反序列化数据
                        data = pickle.loads(cached_data)
                        logger.info("从缓存获取股票数据")
                        return data
                    except Exception as e:
                        logger.warning(f"反序列化缓存数据失败: {e}")
        except Exception as e:
            logger.warning(f"获取缓存失败: {e}")

        try:
            data = await self._run(self._fetch_list_sync)
            try:
                backend = FastAPICache.get_backend()
                if backend:
                    # 序列化数据
                    serialized_data = pickle.dumps(data)
                    await backend.set(self.cache_key, serialized_data, expire=self.cache_expire)
                    logger.info("股票数据已缓存，有效期1小时")
            except Exception as e:
                logger.warning(f"缓存股票数据失败: {e}")
            return data
        except Exception as e:
            # API调用失败，尝试使用缓存
            try:
                backend = FastAPICache.get_backend()
                if backend:
                    cached_data = await backend.get(self.cache_key)
                    if cached_data:
                        try:
                            # 反序列化数据
                            data = pickle.loads(cached_data)
                            logger.info("API调用失败，使用缓存数据")
                            return data
                        except Exception as e:
                            logger.warning(f"反序列化缓存数据失败: {e}")
            except Exception as cache_error:
                logger.warning(f"获取缓存失败: {cache_error}")
            raise

    async def _process_stock_row(self, db: AsyncSession, row) -> Stock:
        """处理单个股票数据行"""
        try:
            # 确保使用正确的字段名
            code = row.get('symbol', row.get('code', ''))
            name = row.get('name', '')
            industry = row.get('industry', '')
            list_date = row.get('list_date', '')

            stock = await StockDao.get_stock_by_code(db, code)
            if stock:
                if stock.name != name:
                    stock.name = name
                    stock.industry = industry
                    stock.IPO = list_date
                    stock.update_time = datetime.now()
                    return stock
            else:
                return Stock(
                    code=code,
                    name=name,
                    industry=industry,
                    IPO=list_date
                )
        except Exception as e:
            code = row.get('symbol', row.get('code', 'unknown'))
            logger.error(f"处理股票 {code} 时出错: {e}", exc_info=True)
            return None

    async def _update_stocks_from_data(self, db: AsyncSession, data) -> int:
        """从数据中更新股票"""
        stocks_to_update = []
        for _, row in data.iterrows():
            stock = await self._process_stock_row(db, row)
            if stock:
                stocks_to_update.append(stock)

        if stocks_to_update:
            try:
                await StockDao.bulk_upsert(db, stocks_to_update)
                logger.info(f"成功批量更新 {len(stocks_to_update)} 只股票")
                return len(stocks_to_update)
            except Exception as e:
                logger.error(f"批量更新股票失败: {e}", exc_info=True)
                return 0
        return 0

    async def sync_stocks(self, db: AsyncSession) -> int:
        """同步股票基础信息"""
        try:
            logger.info("开始同步股票基础信息")
            df = await self.get_stock_list()
            if df is None:
                logger.warning("未获取到股票列表数据")
                return 0

            updated_count = await self._update_stocks_from_data(db, df)
            logger.info(f"同步完成: 处理了 {len(df)} 只股票，更新了 {updated_count} 只股票")
            return updated_count
        except Exception as e:
            error_msg = str(e)
            logger.error(f"同步股票基础信息失败: {error_msg}", exc_info=True)
            
            # 尝试从缓存获取数据并更新
            try:
                backend = FastAPICache.get_backend()
                if backend:
                    cached_data = await backend.get(self.cache_key)
                    if cached_data:
                        try:
                            # 反序列化数据
                            data = pickle.loads(cached_data)
                            logger.info("API调用失败，使用缓存数据进行更新")
                            updated_count = await self._update_stocks_from_data(db, data)
                            if updated_count > 0:
                                logger.info(f"使用缓存数据成功批量更新 {updated_count} 只股票")
                                return updated_count
                        except Exception as e:
                            logger.warning(f"反序列化缓存数据失败: {e}")
            except Exception as cache_error:
                logger.warning(f"获取缓存失败: {cache_error}")

            return 0


# 全局服务实例
stock_service = StockService()

