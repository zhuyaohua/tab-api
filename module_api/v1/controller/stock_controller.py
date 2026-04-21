"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     stock_controller.py
# @Author:   shenfan
# @Time:     2026/4/14 10:30
"""
from fastapi import APIRouter, Request, Depends, Form, BackgroundTasks, Query
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_filter import FilterDepends
from module_api.v1.entity.do.stock_do import Stock
from utils.response_util import ResponseUtil
from config.get_db import get_db
from module_api.v1.entity.vo.user_stock_vo import UserStockListItem, UserStockCreate, UserStockResponse
from module_api.v1.service.stock_service import StockService
from module_api.v1.service.user_stock_service import UserStockService
from module_api.v1.filter.stock_filter import StockFilter
from fastapi_cache.decorator import cache
from utils.cache_util import get_cache_key_builder
from utils.log_util import logger
from typing import Annotated
from utils.auth_util import get_current_active_user
from datetime import datetime

stockController = APIRouter(prefix="/api/v1/stock")


@stockController.post("/add", summary="添加股票")
async def add_stock(request: Request, stock_request: Annotated[UserStockCreate, Form()],
                    db: AsyncSession = Depends(get_db), current_user=Depends(get_current_active_user)):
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
            code=stock_request.code,
            industry=stock_request.industry,
            IPO=stock_request.IPO,
            assets=stock_request.assets,
            bounds=stock_request.bounds
        )

        # 保存股票到数据库
        created_stock = await StockService.create_stock(db, new_stock)
        logger.info(f"股票添加成功: id={created_stock.id}, code={created_stock.code}")

        # 构建响应数据
        stock_response = UserStockResponse.model_validate(created_stock)

        return ResponseUtil.success(data=stock_response)
    except Exception as e:
        logger.error(f"添加股票失败: {str(e)}", exc_info=True)
        return ResponseUtil.error(msg=f"添加股票失败: {str(e)}")


@stockController.get("/user/stocks", summary="获取当前用户关联的股票")
async def get_user_stocks(request: Request, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_active_user)):
    """
    获取当前用户关联的股票列表
    :param request: 请求对象
    :param db: 数据库会话
    :param current_user: 当前用户
    :return: 用户关联的股票列表
    """
    try:
        logger.info(f"开始获取用户关联的股票: user_id={current_user.id}")
        stocks = await UserStockService.get_user_stocks(db, current_user.id)
        logger.info(f"获取用户关联的股票成功，共{len(stocks)}条")
        
        # 构建响应数据
        stock_responses = [UserStockResponse.model_validate(stock) for stock in stocks]
        
        return ResponseUtil.success(data=stock_responses)
    except Exception as e:
        logger.error(f"获取用户关联的股票失败: {str(e)}", exc_info=True)
        return ResponseUtil.error(msg=f"获取用户关联的股票失败: {str(e)}")


@stockController.post("/user/stocks", summary="添加用户股票关联")
async def add_user_stock(request: Request, stock_id: Annotated[str, Query()], db: AsyncSession = Depends(get_db), current_user=Depends(get_current_active_user)):
    """
    添加用户股票关联
    :param request: 请求对象
    :param stock_id: 股票ID
    :param db: 数据库会话
    :param current_user: 当前用户
    :return: 添加结果
    """
    try:
        logger.info(f"开始添加用户股票关联: user_id={current_user.id}, stock_id={stock_id}")
        result = await UserStockService.add_user_stock(db, current_user.id, stock_id)
        if result:
            logger.info("添加用户股票关联成功")
            return ResponseUtil.success(msg="添加用户股票关联成功")
        else:
            logger.warning("股票不存在")
            return ResponseUtil.failure(msg="股票不存在")
    except Exception as e:
        logger.error(f"添加用户股票关联失败: {str(e)}", exc_info=True)
        return ResponseUtil.error(msg=f"添加用户股票关联失败: {str(e)}")


@stockController.delete("/user/stocks/{stock_id}", summary="移除用户股票关联")
async def remove_user_stock(request: Request, stock_id: str, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_active_user)):
    """
    移除用户股票关联
    :param request: 请求对象
    :param stock_id: 股票ID
    :param db: 数据库会话
    :param current_user: 当前用户
    :return: 移除结果
    """
    try:
        logger.info(f"开始移除用户股票关联: user_id={current_user.id}, stock_id={stock_id}")
        result = await UserStockService.remove_user_stock(db, current_user.id, stock_id)
        if result:
            logger.info("移除用户股票关联成功")
            return ResponseUtil.success(msg="移除用户股票关联成功")
        else:
            logger.warning("用户股票关联不存在")
            return ResponseUtil.failure(msg="用户股票关联不存在")
    except Exception as e:
        logger.error(f"移除用户股票关联失败: {str(e)}", exc_info=True)
        return ResponseUtil.error(msg=f"移除用户股票关联失败: {str(e)}")


# @stockController.post("/update", summary="手动更新股票数据")
# async def update_stock(background_tasks: BackgroundTasks, request: Request, db: AsyncSession = Depends(get_db), current_user=Depends(get_current_active_user)):
#     """
#     手动触发股票数据更新
#     :param background_tasks: 后台任务
#     :param request: 请求对象
#     :param db: 数据库会话
#     :return: 更新结果
#     """
#     try:
#         logger.info("开始手动更新股票数据")
#         # 将任务添加到后台
#         background_tasks.add_task(update_stock_task)
#         logger.info("已添加股票数据更新任务到后台")
#         return ResponseUtil.success(msg="股票数据更新任务已启动，正在后台执行")
#     except Exception as e:
#         logger.error(f"手动更新股票数据失败: {e}", exc_info=True)
#         return ResponseUtil.error(msg=f"股票数据更新失败: {str(e)}")
#
#
# async def update_stock_task():
#     """
#     后台任务：更新股票数据
#     """
#     try:
#         logger.info("后台任务开始执行股票数据更新")
#         async for db in get_db():
#             result = await update_stock_data(db)
#             if result:
#                 logger.info("股票数据更新成功")
#             else:
#                 logger.warning("股票数据更新失败")
#             break
#     except Exception as e:
#         logger.error(f"后台任务执行股票数据更新失败: {e}", exc_info=True)
#
#
# @stockController.get("/list", summary="获取股票列表")
# async def get_stocks(request: Request, db: AsyncSession = Depends(get_db),
#                     current_user=Depends(get_current_active_user),
#                     stock_filter: StockFilter = FilterDepends(StockFilter)) -> Page[StockResponse]:
#     """
#     获取股票列表（不实时获取详细信息，详细信息通过后台任务更新）
#     :param request:
#     :param db:
#     :return:
#     """
#     try:
#         query = StockService.get_stock_list_query(stock_filter)
#         # 使用paginate函数进行分页查询
#         page_result = await paginate(db, query)
#         return ResponseUtil.success(data=page_result)
#     except Exception as e:
#         logger.error(f"获取股票列表失败: {str(e)}", exc_info=True)
#         return ResponseUtil.error(msg=f"获取股票列表失败: {str(e)}")
#
#
# @stockController.get("/detail/{code}", summary="获取单个股票详细信息")
# async def get_stock_detail(code: str, request: Request, db: AsyncSession = Depends(get_db)):
#     """
#     获取单个股票的详细信息（从akshare实时获取）
#     :param code: 股票代码
#     :param request: 请求对象
#     :param db: 数据库会话
#     :return: 股票详细信息
#     """
#     try:
#         logger.info(f"开始获取股票详细信息: code={code}")
#         stock_info = await get_stock_info(code)
#
#         if not stock_info:
#             return ResponseUtil.error(msg="获取股票详细信息失败")
#
#         return ResponseUtil.success(data=stock_info)
#     except Exception as e:
#         logger.error(f"获取股票详细信息失败: code={code}, error={e}", exc_info=True)
#         return ResponseUtil.error(msg=f"获取股票详细信息失败: {str(e)}")
