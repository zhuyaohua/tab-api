"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     stock_filter.py
@Author:   shenfan
@Time:     2026/4/10 14:48
"""
from pydantic import Field
from fastapi_filter.contrib.sqlalchemy import Filter
from module_api.v1.entity.do.stock_do import Stock
from typing import Optional


class StockFilter(Filter):
    """
    股票管理模块过滤器
    """
    name: Optional[str] = Field(None, description="股票名（模糊查询）")
    code: Optional[str] = Field(None, description="股票代码（模糊查询）")
    order_by: list[str] = Field(default=["-create_time"], description="排序字段")

    class Constants(Filter.Constants):
        model = Stock
        ordering_field_name = "order_by"
        search_model_fields = ["name", "code"]
