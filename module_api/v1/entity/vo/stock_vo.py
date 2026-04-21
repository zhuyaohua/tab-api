"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     stock_vo.py
@Author:   shenfan
@Time:     2026/4/9 15:30
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class StockBase(BaseModel):
    """
    股票基础模型
    """
    code: str = Field(..., max_length=6, description="股票代码")
    name: str = Field(..., max_length=64, description="股票名称")
    industry: str = Field(..., description="所属行业")
    IPO: datetime = Field(..., description="上市时间")
    assets: int = Field(..., description="总市值")
    bounds: int = Field(..., description="流通市值")


class StockCreate(StockBase):
    """
    创建股票模型
    """
    pass


class StockUpdate(BaseModel):
    """
    更新股票模型
    """
    code: Optional[str] = Field(None, max_length=6, description="股票代码")
    name: Optional[str] = Field(None, max_length=64, description="股票名称")
    industry: str = Field(..., description="所属行业")
    assets: int = Field(..., description="总市值")
    bounds: int = Field(..., description="流通市值")
    update_time: datetime = Field(..., description="更新时间")
    deleted: int = Field(..., description="是否删除")


class StockResponse(StockBase):
    """
    股票响应模型
    """
    id: str
    create_time: datetime
    update_time: datetime
    deleted: int

    class Config:
        from_attributes = True


class StockListItem(StockResponse):
    """
    股票列表项模型
    """
    pass
