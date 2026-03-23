"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     user_controller.py
@Author:   shenfan
@Time:     2026/3/2 15:38
"""
from fastapi import APIRouter, Request, Depends, Form
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi_pagination import Page
from fastapi_pagination.ext.sqlalchemy import paginate
from fastapi_filter import FilterDepends
from module_api.v1.entity.do.user_do import User
from utils.encryptor import Encryptor
from utils.response_util import ResponseUtil
from config.get_db import get_db
from module_api.v1.entity.vo.user_vo import LoginRequestModel, RegisterRequestModel, LoginResponseModel, \
    UserListItemModel, UserResponseModel
from module_api.v1.service.user_service import UserService
from module_api.v1.filter.user_filter import UserFilter
from fastapi_cache.decorator import cache
from utils.cache_util import get_cache_key_builder
from utils.log_util import logger
from utils.auth_util import get_current_active_user, oauth2_scheme
from typing import Annotated

userController = APIRouter(prefix="/api/v1/user")


@userController.post("/login", summary="用户登录")
async def login(request: Request, login_request: Annotated[LoginRequestModel, Form()],
                db: AsyncSession = Depends(get_db)):
    """
    用户登录
    
    :param request: 请求对象
    :param login_request: 登录请求数据
    :param db: 数据库会话
    :return: 登录结果
    """
    # 检查用户是否存在
    user = await UserService.get_user_by_username(db, login_request.username)
    if not user:
        return ResponseUtil.error(data="用户名不存在")

    # 检查密码是否正确
    encrypted_password = Encryptor.sm3_encrypt(login_request.password)
    if user.password != encrypted_password:
        return ResponseUtil.error(data="密码错误")

    # 检查用户是否被删除或未激活
    if user.deleted == 1:
        return ResponseUtil.error(data="用户已被删除")
    if user.actived == 0:
        return ResponseUtil.error(data="用户未激活")

    # 生成真实JWT token（异步版本，带Redis存储）
    from utils.jwt_util import JwtUtil
    token = await JwtUtil.create_token_async(data={"sub": str(user.id), "username": user.username})

    # 构建用户响应模型
    user_response = UserResponseModel.model_validate(user)
    # 创建登录响应模型实例
    login_response = LoginResponseModel(token=token, **user_response.model_dump())

    return ResponseUtil.success(data=login_response, msg="登录成功")


@userController.post("/register", summary="用户注册")
async def register(request: Request, register_request: Annotated[RegisterRequestModel, Form()], db: AsyncSession = Depends(get_db)):
    """
    用户注册

    :param request: 请求对象
    :param register_request: 注册请求数据
    :param db: 数据库会话
    :return: 注册结果
    """
    # 检查用户名是否已存在
    existing_user = await UserService.get_user_by_username(db, register_request.username)
    if existing_user:
        return ResponseUtil.failure(data="用户名已存在")

    # 加密密码
    encrypted_password = Encryptor.sm3_encrypt(register_request.password)

    # 创建新用户
    new_user = User(
        username=register_request.username,
        password=encrypted_password,
        email=register_request.email,
        phone=register_request.phone
    )

    # 保存用户到数据库
    created_user = await UserService.create_user(db, new_user)

    # 构建响应数据
    user_response = UserResponseModel.model_validate(created_user)

    return ResponseUtil.success(data=user_response)


@userController.get("/info", summary="获取当前用户信息")
async def get_current_user_info(current_user=Depends(get_current_active_user)):
    """
    获取当前用户信息，需要token认证
    
    :param current_user: 当前登录用户
    :return: 当前用户信息
    """
    # 构建用户响应模型
    user_response = UserResponseModel.model_validate(current_user)
    return ResponseUtil.success(data=user_response)


@userController.get("/list", summary="获取所有用户列表")
async def get_all_users(current_user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db),
                        user_filter: UserFilter = FilterDepends(UserFilter)) -> Page[UserResponseModel]:
    """
    获取所有用户列表，支持分页和用户名模糊查询，需要token认证
    
    :param current_user: 当前登录用户
    :param db: 数据库会话
    :param user_filter: 用户过滤对象，支持用户名模糊查询
    :return: 分页后的用户列表
    """
    # 获取用户查询对象
    query = UserService.get_user_list_query(user_filter)
    # 使用paginate函数进行分页查询
    page_result = await paginate(db, query)

    return ResponseUtil.success(data=page_result)


@userController.delete("/delete", summary="删除用户")
async def delete_user(user_id: Annotated[int, Form(..., description="用户ID")],
                      current_user=Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    """
    根据用户ID删除当前用户
    :param user_id:
    :param current_user:
    :param db:
    :return:
    """
    result = await UserService.delete_user(db, user_id=user_id)
    data = None
    if not result:
        data = f"{user_id}不存在"
        return ResponseUtil.failure(data=data)
    return ResponseUtil.success(data=data)




@userController.post("/logout", summary="用户登出")
async def logout(current_user=Depends(get_current_active_user), token: str = Depends(oauth2_scheme)):
    """
    用户登出
    :param current_user: 当前登录用户
    :param token: 从请求头中获取的令牌
    :return: 登出结果
    """
    from utils.jwt_util import JwtUtil
    # 从Redis中删除token
    result = await JwtUtil.revoke_token_async(token)
    if result:
        return ResponseUtil.success(msg="登出成功")
    else:
        return ResponseUtil.error(msg="登出失败")
