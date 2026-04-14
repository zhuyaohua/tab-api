"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     stock_controller.py
@Author:   shenfan
@Time:     2026/4/14 10:30
"""
from fastapi import APIRouter, Request, Depends, Form
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_filter import FilterDepends
from module_api.v1.entity.do.stock_do import Stock
from utils.response_util import ResponseUtil
from config.get_db import get_db
from module_api.v1.entity.vo.stock_vo import StockCreate, StockResponse, StockListItem, StockUpdate
from module_api.v1.service.stock_service import StockService
from module_api.v1.filter.stock_filter import StockFilter
from fastapi_cache.decorator import cache
from utils.cache_util import get_cache_key_builder
from utils.log_util import logger
from utils.akshare_util import update_stock_data
from typing import Annotated

stockController = APIRouter(prefix="/api/v1/stock")


@stockController.post("/add", summary="添加股票")
async def add(request: Request, stock_request: Annotated[StockCreate, Form()], db: AsyncSession = Depends(get_db)):
    """
    添加股票
    :param request: 请求对象
    :param stock_request: 注册请求数据
    :param db: 数据库会话
    :return: 注册结果
    """
    try:
        logger.info(f"开始添加股票: code={stock_request.code}, name={stock_request.name}")
        
        # 检查股票是否已存在
        existing_stock = await StockService.get_stock_by_code(db, stock_request.code)
        if existing_stock:
            logger.warning(f"股票已存在: code={stock_request.code}")
            return ResponseUtil.failure(data="股票已存在")

        # 创建新股票
        new_stock = Stock(
            name=stock_request.name,
            code=stock_request.code
        )

        # 保存股票到数据库
        created_stock = await StockService.create_stock(db, new_stock)
        logger.info(f"股票添加成功: id={created_stock.id}, code={created_stock.code}")

        # 构建响应数据
        stock_response = StockResponse.model_validate(created_stock)

        return ResponseUtil.success(data=stock_response)
    except Exception as e:
        logger.error(f"添加股票失败: {str(e)}", exc_info=True)
        return ResponseUtil.error(msg=f"添加股票失败: {str(e)}")


@stockController.post("/update", summary="手动更新股票数据")
async def update_stock(request: Request, db: AsyncSession = Depends(get_db)):
    """
    手动触发股票数据更新
    :param request: 请求对象
    :param db: 数据库会话
    :return: 更新结果
    """
    try:
        logger.info("开始手动更新股票数据")
        # 调用更新函数
        result = await update_stock_data(db)
        if result:
            logger.info("股票数据更新成功")
            return ResponseUtil.success(msg="股票数据更新成功")
        else:
            logger.warning("股票数据更新失败")
            return ResponseUtil.error(msg="股票数据更新失败")
    except Exception as e:
        logger.error(f"手动更新股票数据失败: {e}", exc_info=True)
        return ResponseUtil.error(msg=f"股票数据更新失败: {str(e)}")
