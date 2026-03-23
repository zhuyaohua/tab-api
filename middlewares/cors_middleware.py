"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     cors_middleware.py
@Author:   shenfan
@Time:     2026/2/28 16:55
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware


def add_cors_middleware(app: FastAPI):
    """
    添加跨域中间件
    :param app: FastAPI对象
    :return:
    """
    # 前端页面URL
    origins = [
        "http:localhost:80",
        "http:127.0.0.1:80"
    ]

    #################################### 后台api允许跨域 ####################################
    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"]
    )
