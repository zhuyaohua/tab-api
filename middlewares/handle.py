"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     handle.py
@Author:   shenfan
@Time:     2026/2/28 16:53
"""
from fastapi import FastAPI

from middlewares.cors_middleware import add_cors_middleware
from middlewares.gzip_middleware import add_gzip_middleware
from middlewares.time_middleware import add_user_time_middleware


def handle_middleware(app: FastAPI):
    """
    全局中间件处理
    """
    #################################### 加载跨域中间件 ####################################
    add_cors_middleware(app)

    #################################### 加载gzip压缩中间件 ####################################
    add_gzip_middleware(app)

    #################################### 加载请求耗时中间件 ####################################
    add_user_time_middleware(app)