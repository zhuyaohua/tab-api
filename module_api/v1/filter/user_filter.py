"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_filter.py
@Author:   shenfan
@Time:     2026/3/3 15:22
"""
from pydantic import Field
from fastapi_filter.contrib.sqlalchemy import Filter
from module_api.v1.entity.do.user_do import User
from typing import Optional
from datetime import datetime

"""
过滤器操作符说明：
{
  "eq": "等于（默认，可无后缀）",
  "neq": "不等于",
  "ne": "不等于（同 neq）",
  "not": "不等于（同 neq）",
  "gt": "大于",
  "gte": "大于等于",
  "lt": "小于",
  "lte": "小于等于",
  "in": "包含在列表",
  "not_in": "不包含在列表",
  "nin": "不包含在列表（同 not_in）",
  "like": "模糊匹配（大小写敏感）",
  "ilike": "模糊匹配（大小写不敏感）",
  "isnull": "为空",
  "notnull": "不为空（同 isnotnull）",
  "isnotnull": "不为空"
}
官方地址：https://fastapi-filter.netlify.app/
"""


class UserFilter(Filter):
    """
    用户管理模块过滤器
    """
    username: Optional[str] = Field(None, description="用户名（模糊查询）")
    email: Optional[str] = Field(None, description="邮箱（模糊查询）")
    phone: Optional[str] = Field(None, description="手机号（精确查询）")
    is_active: Optional[int] = Field(None, description="是否激活（0-未激活，1-已激活）")
    create_time__gte: Optional[datetime] = Field(None, description="创建时间起始")
    create_time__lte: Optional[datetime] = Field(None, description="创建时间结束")
    order_by: list[str] = Field(default=["-create_time"], description="排序字段")

    class Constants(Filter.Constants):
        model = User
        ordering_field_name = "order_by"
        search_model_fields = ["username", "email", "phone"]