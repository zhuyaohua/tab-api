"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     stock_do.py
@Author:   shenfan
@Time:     2026/3/26 16:11
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, Enum
from config.database import Base


class Stock(Base):
    """
    股票表
    """
    __tablename__ = "stock"
    id = Column(Integer, primary_key=True)
    code = Column(String(6), nullable=False, comment="股票代码")
    name = Column(String(64), nullable=False, comment="股票名称")
    email = Column(String(50), nullable=True, comment="邮箱")
    phone = Column(String(50), nullable=False, comment="手机号")
    is_admin = Column(Integer, default=0, comment="管理员")
    create_time = Column(DateTime, nullable=False, comment="创建时间")
    update_time = Column(DateTime, nullable=False, comment="更新时间")
    deleted = Column(Integer, nullable=False, comment="是否删除")
    actived = Column(Integer, nullable=False, comment="是否激活")
