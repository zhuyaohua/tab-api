"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_vo.py
@Author:   shenfan
@Time:     2026/2/6 10:45
"""
import re

"""
模型定义
"""
from datetime import datetime
from typing import List
from pydantic import BaseModel, Field, EmailStr, ConfigDict, field_validator, model_validator


#################################请求体实体###################################
class LoginRequestModel(BaseModel):
    """
    登录请求体
    """
    username: str = Field(..., description="用户名", min_length=3, max_length=20, examples=["shenfan"])
    password: str = Field(..., description="密码", min_length=6, max_length=20, examples=["Cbim@2026"])


class RegisterRequestModel(BaseModel):
    """
    注册请求体
    """
    username: str = Field(..., description="用户名", min_length=3, max_length=20, examples=["shenfan"])
    password: str = Field(..., description="密码", min_length=6, max_length=20, examples=["Cbim@2026"])
    confirm_password: str = Field(..., description="确认密码", min_length=6, max_length=20, examples=["Cbim@2026"])
    email: EmailStr = Field(..., description="邮箱", examples=["shenfan@cbim.org.cn"])
    phone: str = Field(..., description="手机号", examples=["17222186710"])

    @classmethod
    @field_validator("username")
    def validate_username(cls, v: str) -> str:
        """
        验证用户名：只能包含字母、数字、下划线
        :param v:
        :return:
        """
        if not re.match(r"^[a-zA-Z0-9]+$", v):
            raise ValueError("用户只能包含字母、数字、下划线")
        if v.startswith("_"):
            raise ValueError("用户名不能以下划线开头")
        return v

    @classmethod
    @field_validator("password")
    def validate_password(cls, v: str) -> str:
        """
        验证密码强度：必须由数字、字母和特殊字符(!@#$%^&*)组成且8位以上
        :param v:
        :return:
        """
        if not re.match(r"^(?=.*[a-zA-Z])(?=.*\d)(?=.*[!@#$%^&*]).{8,}$", v):
            raise ValueError("必须由数字、字母和特殊字符(!@#$%^&*)组成且8位以上")
        return v

    @field_validator('phone')
    @classmethod
    def validate_phone(cls, v: str) -> str:
        """
        验证手机号：中国大陆手机号格式
        """
        if not re.match(r'^1[3-9]\d{9}$', v):
            raise ValueError('手机号格式不正确')
        return v

    @model_validator(mode='after')
    def validate_passwords_match(self):
        """
        验证两次密码是否一致
        """
        if self.password != self.confirm_password:
            raise ValueError('两次密码输入不一致')
        return self


class LogoutRequestModel(BaseModel):
    """
    登出请求体
    """
    token: str = Field(..., description="令牌")


################################# 响应体实例 #################################
class UserResponseModel(BaseModel):
    """
    用户详情响应体（用于登录、个人信息等）
    """
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")
    phone: str = Field(..., description="手机号")
    is_admin: int = Field(..., description="管理员")
    create_time: datetime = Field(..., description="创建时间")
    update_time: datetime = Field(..., description="更新时间")
    deleted: int = Field(..., description="是否删除")
    actived: int = Field(..., description="是否激活")


class UserListItemModel(BaseModel):
    """
    用户列表项响应体（用于列表展示）
    """
    model_config = ConfigDict(from_attributes=True)

    id: int = Field(..., description="用户ID")
    username: str = Field(..., description="用户名")
    email: str = Field(..., description="邮箱")
    phone: str = Field(..., description="手机号")
    is_admin: int = Field(..., description="管理员")
    create_time: datetime = Field(..., description="创建时间")
    actived: int = Field(..., description="是否激活")


class LoginResponseModel(UserResponseModel):
    """
    登录响应体
    """
    token: str = Field(..., description="令牌")


if __name__ == "__main__":
    pass
