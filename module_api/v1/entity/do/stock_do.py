"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     stock_do.py
@Author:   shenfan
@Time:     2026/3/26 16:11
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, Enum, BigInteger
from config.database import Base


class Stock(Base):
    """
    股票表
    """
    __tablename__ = "stock"
    id = Column(String(18), primary_key=True, autoincrement=False)
    code = Column(String(6), nullable=False, comment="股票代码")
    name = Column(String(64), nullable=False, comment="股票名称")
    industry = Column(String(64), nullable=False, comment="所属行业")
    IPO = Column(String(64), nullable=False, comment="上市时间")
    assets = Column(Integer, nullable=False, comment="总市值")
    bounds = Column(Integer, nullable=False, comment="流通市值")
    create_time = Column(DateTime, nullable=False, comment="创建时间")
    update_time = Column(DateTime, nullable=False, comment="更新时间")
    deleted = Column(Integer, nullable=False, comment="是否删除")
