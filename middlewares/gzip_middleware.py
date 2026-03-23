"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     gzip_middleware.py
@Author:   shenfan
@Time:     2026/2/28 17:00
"""
from fastapi import FastAPI
from starlette.middleware.gzip import GZipMiddleware

def add_gzip_middleware(app: FastAPI):
    """
    添加gzip压缩中间件
    :param app: FastAPI对象
    :return:
    """
    app.add_middleware(GZipMiddleware, minimum_size=1000, compresslevel=9)