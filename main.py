"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     main.py
@Author:   shenfan
@Time:     2026/2/28 15:25
"""
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from config.env import AppConfig
from config.get_db import init_create_table, get_db
from config.get_redis import init_redis, close_redis
from exceptions.handle import handle_exception
from middlewares.handle import handle_middleware
from module_api.v1.controller.user_controller import userController
from module_api.v1.controller.stock_controller import stockController
from utils.log_util import logger
from utils.migrations_util import DatabaseMigration
from utils.cache_util import init_cache
from fastapi_pagination import add_pagination
from utils.scheduler import run_scheduler
import threading
from fastapi.staticfiles import StaticFiles
from fastapi.openapi.docs import get_swagger_ui_html


###################################生命周期#################################
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"{AppConfig.app_name}开始启动")

    # 初始化Redis（如果失败则继续启动）
    try:
        await init_redis(app)
        logger.info("Redis初始化成功")
    except Exception as e:
        logger.error(f"Redis初始化失败: {str(e)}", exc_info=True)

    # 初始化缓存（如果失败则继续启动）
    try:
        await init_cache(app)
        logger.info("缓存初始化成功")
    except Exception as e:
        logger.error(f"缓存初始化失败: {str(e)}", exc_info=True)

    # 初始化数据库表
    try:
        await init_create_table()
        logger.info("数据库表初始化成功")
    except Exception as e:
        logger.error(f"数据库表初始化失败: {str(e)}", exc_info=True)

    ############################## 数据库迁移 ##############################
    try:
        async for db in get_db():
            await DatabaseMigration.run_all_migrations(db)
            logger.info("数据库迁移成功")
            break
    except Exception as e:
        logger.error(f"数据库迁移失败: {str(e)}", exc_info=True)

    logger.info(f"{AppConfig.app_name}启动完成")
    yield

    logger.info(f"{AppConfig.app_name}开始关闭")

    # 关闭Redis（如果失败则继续关闭）
    try:
        await close_redis(app)
        logger.info("Redis关闭成功")
    except Exception as e:
        logger.error(f"Redis关闭失败: {str(e)}", exc_info=True)

    logger.info(f"{AppConfig.app_name}已关闭")


###################################创建应用#################################
app = FastAPI(
    debug=False,
    title=AppConfig.app_name,
    description=f"{AppConfig.app_name}接口文档",
    version=AppConfig.app_version,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan
)
# 挂载静态文件目录，将本地的 ./swagger-ui 目录映射到 /static/swagger-ui 路径
app.mount("/static/swagger-ui", StaticFiles(directory="swagger-ui"), name="static")


@app.get("/docs", include_in_schema=False)
async def custom_swagger_ui_html():
    return get_swagger_ui_html(
        swagger_js_url="/static/swagger-ui/swagger-ui-bundle.js",
        swagger_css_url="/static/swagger-ui/swagger-ui.css",
        openapi_url=app.openapi_url,
        title=AppConfig.app_name
    )


#################################### 注册分页器 ####################################
add_pagination(app)
#################################### 注册中间件 ####################################
handle_middleware(app)
#################################### 注册异常 ####################################
handle_exception(app)
#################################### 路由列表 ####################################
controller_list = [
    {'router': userController, 'tags': ['用户管理']},
    {'router': stockController, 'tags': ['股票管理']},
]
#################################### 路由注册 ####################################
for controller in controller_list:
    app.include_router(router=controller.get('router'), tags=controller.get('tags'))

# 启动定时任务调度器
def start_scheduler():
    """
    启动定时任务调度器
    """
    scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
    scheduler_thread.start()
    logger.info("定时任务调度器线程已启动")


if __name__ == '__main__':
    # 启动定时任务调度器
    start_scheduler()
    uvicorn.run("main:app", host="127.0.0.1", port=8081, reload=True)
