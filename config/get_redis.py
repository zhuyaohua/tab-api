"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     get_redis.py
@Author:   shenfan
@Time:     2026/1/26 10:15
"""
from typing import Optional
from fastapi import Request
from utils.redis_client import RedisUtil
from config.env import RedisConfig
from utils.log_util import logger


async def init_redis(app: Optional[object] = None):
    """
    初始化Redis单例连接池并可选项实例保存到FastAPI的app.state.redis
    在应用启动时调用（lifespan/startup）
    返回创建的redis实例
    :param app:
    :return:
    """
    redis = await RedisUtil.get_client(RedisConfig.redis_database)
    if app is not None and hasattr(app, "state"):
        try:
            app.state.redis = redis
        except Exception as e:
            logger.warning(f"设置app.state.redis失败{e}")
    return redis


async def get_redis(request: Optional[Request] = None):
    """
    获取redis单例实例：如果在FastAPI请求上下文中且app.state.redis可用，则优先返回。
    可在路由中作为Depends(get_redis)使用
    :param request:
    :return:
    """
    try:
        if request is not None and hasattr(request.app, "state") and getattr(request.app.state, "redis",
                                                                             None) is not None:
            return request.app.state.redis
    except Exception:
        # 忽略并返回全局单例
        pass
    return await RedisUtil.get_client()


async def close_redis(app: Optional[object] = None):
    """
    关闭Redis单例并清理 app.state.redis
    在应用shutdown时调用
    :param app:
    :return:
    """
    await RedisUtil.close_all(app)


if __name__ == "__main__":
    pass

