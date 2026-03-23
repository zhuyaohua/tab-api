"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     auth_util.py
@Author:   shenfan
@Time:     2026/3/19 10:15
"""
"""
认证工具类
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from config.get_db import get_db
from utils.jwt_util import JwtUtil
from module_api.v1.service.user_service import UserService
from typing import Optional
from utils.response_util import ResponseUtil

# OAuth2密码Bearer令牌
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/user/login")


async def get_current_user(token: str = Depends(oauth2_scheme), db: AsyncSession = Depends(get_db)) -> Optional[dict]:
    """
    获取当前用户
    :param token: JWT token
    :param db: 数据库会话
    :return: 当前用户对象
    """
    # 验证token（使用异步版本，带Redis验证）
    payload = await JwtUtil.verify_token_async(token)
    if payload is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 获取用户ID
    user_id = payload.get("sub")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的认证凭据",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # 查询用户信息
    user = await UserService.get_user_by_id(db, int(user_id))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户不存在",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


async def get_current_active_user(current_user=Depends(get_current_user)) -> Optional[dict]:
    """
    获取当前激活用户
    :param current_user: 当前用户
    :return: 当前激活用户对象
    """
    if current_user.deleted == 1:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户已被删除",
        )
    if current_user.actived == 0:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="用户未激活",
        )

    return current_user
