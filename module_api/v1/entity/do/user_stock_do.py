"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_stock_do.py
@Author:   shenfan
@Time:     2026/4/20 11:00
"""
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from config.database import Base


class UserStock(Base):
    """
    用户股票关联表
    """
    __tablename__ = "user_stock"
    id = Column(String(64), primary_key=True, autoincrement=False)
    user_id = Column(String(64), ForeignKey("user.id"), nullable=False, comment="用户ID")
    stock_id = Column(String(18), ForeignKey("stock.id"), nullable=False, comment="股票ID")
    create_time = Column(DateTime, nullable=False, comment="创建时间")
    update_time = Column(DateTime, nullable=False, comment="更新时间")
    deleted = Column(Integer, nullable=False, default=0, comment="是否删除")
