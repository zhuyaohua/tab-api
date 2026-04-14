"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_do.py
@Author:   shenfan
@Time:     2026/2/2 16:26
"""
"""
数据库定义
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, JSON, Enum, BigInteger
from config.database import Base


class User(Base):
    """
    用户表
    """
    __tablename__ = "user"
    id = Column(BigInteger, primary_key=True, autoincrement=False)
    username = Column(String(50), nullable=False, comment="用户名")
    password = Column(String(64), nullable=False, comment="密码")
    email = Column(String(50), nullable=True, comment="邮箱")
    phone = Column(String(50), nullable=False, comment="手机号")
    is_admin = Column(Integer, default=0, comment="管理员")
    create_time = Column(DateTime, nullable=False, comment="创建时间")
    update_time = Column(DateTime, nullable=False, comment="更新时间")
    deleted = Column(Integer, nullable=False, comment="是否删除")
    actived = Column(Integer, nullable=False, comment="是否激活")



