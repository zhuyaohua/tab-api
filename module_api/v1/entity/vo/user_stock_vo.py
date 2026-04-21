"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_stock_vo.py
@Author:   shenfan
@Time:     2026/4/20 16:00
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional


class UserStockBase(BaseModel):
    """
    用户股票关联模型
    """
    user_id: str = Field(..., description="用户ID")
    stock_id: str = Field(..., description="股票ID")


class UserStockResponse(UserStockBase):
    """
    响应模型
    """
    id: str
    create_time: datetime
    update_time: datetime
    deleted: int

    class Config:
        from_attributes = True


class UserStockCreate(UserStockBase):
    """
    关联股票模型
    """
    pass


class UserStockListItem(UserStockResponse):
    """
    股票列表项模型
    """
    pass
