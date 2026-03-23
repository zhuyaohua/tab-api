"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     time_middleware.py
@Author:   shenfan
@Time:     2026/2/28 17:03
"""
import time
from fastapi import Request, FastAPI
from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.responses import Response
from utils.log_util import logger
import json
from starlette.requests import Request as StarletteRequest


class UseTimeMiddleware(BaseHTTPMiddleware):
    """
    计算耗时中间件，同时记录访问日志
    """

    def __init__(self, app):
        super().__init__(app)
        
    # 闭包函数，避免每次请求都创建新的receive函数
    @staticmethod
    def create_receive(body):
        async def receive():
            return {"type": "http.request", "body": body, "more_body": False}
        return receive

    #################################### 重写BaseHTTPMiddleware类中的dispatch方法 ####################################
    async def dispatch(
            self, request: Request, call_next: RequestResponseEndpoint
    ) -> Response:
        """请求耗时和访问日志记录"""
        # 记录请求开始时间
        start_time = time.time()

        # 获取请求信息
        path = request.url.path
        method = request.method
        content_type = request.headers.get("content-type", "")

        # 获取请求参数
        params = {}
        if method == "GET":
            # GET请求参数在query中
            params = dict(request.query_params)
        else:
            # 根据content-type类型，使用不同的方法获取请求参数
            try:
                body = b""
                
                if content_type.startswith("multipart/form-data"):
                    # 先读取原始请求体用于重置
                    body = await request.body()
                    
                    # 重置请求体，确保可以读取form数据
                    request._receive = self.create_receive(body)
                    
                    # 解析multipart/form-data
                    form_data = await request.form()
                    fields_dict = {}
                    files_dict = {}
                    
                    # 遍历所有表单字段
                    for key, value in form_data.items():
                        if hasattr(value, "filename"):
                            # 文件字段
                            files_dict[key] = {
                                "filename": value.filename,
                                "content_type": value.content_type,
                                "size": 0  # 不读取文件内容，避免消耗过多内存
                            }
                        else:
                            # 普通字段
                            fields_dict[key] = value
                    
                    params = {
                        "fields": fields_dict,
                        "files": files_dict
                    }
                else:
                    # 读取请求体
                    body = await request.body()
                    
                    # 解析请求体
                    if content_type.startswith("application/json"):
                        # JSON格式
                        try:
                            params = json.loads(body.decode("utf-8", errors="ignore")) if body else {}
                        except:
                            params = {}
                    elif content_type.startswith("application/x-www-form-urlencoded"):
                        # 表单格式
                        try:
                            from urllib.parse import parse_qs
                            form_params = parse_qs(body.decode("utf-8", errors="ignore"))
                            # 处理重复参数，只保留第一个值
                            for key in form_params:
                                if isinstance(form_params[key], list) and len(form_params[key]) > 0:
                                    form_params[key] = form_params[key][0]
                            params = form_params
                        except:
                            params = {}
                    elif content_type.startswith("text/"):
                        # 文本格式
                        params = {"text": body.decode("utf-8", errors="ignore")}
                    elif body:
                        # 其他格式，记录原始内容
                        params = {"raw": body.decode("utf-8", errors="ignore")}
                    else:
                        # 空body
                        params = {}
                
                # 重置请求体，确保后续处理器可以再次读取
                # 使用闭包函数，避免每次请求都创建新的receive函数
                request._receive = self.create_receive(body)
            except Exception as e:
                logger.error(f"请求参数解析失败: {str(e)}")
                params = {"error": str(e), "content_type": content_type}


        # 调用下一个中间件或路由处理函数
        response = await call_next(request)

        # 计算耗时
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)

        # 记录响应日志
        logger.info(
            f"路径: {path}, 方法: {method},参数: {json.dumps(params, ensure_ascii=False)}, 状态码: {response.status_code}, 耗时: {process_time:.4f}秒")

        return response


def add_user_time_middleware(app: FastAPI):
    """注册中间件"""
    app.add_middleware(UseTimeMiddleware)
