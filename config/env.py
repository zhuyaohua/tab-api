"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     env.py
@Author:   shenfan
@Time:     2026/1/6 15:21
"""
import argparse
import os
import sys
from dotenv import load_dotenv
from functools import lru_cache
from pydantic_settings import BaseSettings
from typing import Literal


class AppSettings(BaseSettings):
    """
    应用配置
    """

    app_env: str = os.getenv("APP_ENV", "dev")
    app_name: str = os.getenv("APP_NAME", "FastAPIStarter")
    app_root_path: str = os.getenv("APP_ROOT_PATH", "/dev-api")
    app_host: str = os.getenv("APP_HOST", "127.0.0.1")
    app_port: int = os.getenv("APP_PORT", 9099)
    app_version: str = os.getenv("APP_VERSION", "1.0.0")
    app_reload: bool = os.getenv("APP_RELOAD", True)
    app_ip_location_query: bool = os.getenv("APP_IP_LOCATION_QUERY", True)
    app_same_time_login: bool = os.getenv("APP_SAME_TIME_LOGIN", True)
    log_path: str = os.getenv("LOG_PATH", "logs/")


class JwtSettings(BaseSettings):
    """
    Jwt(json web token)配置
    """

    jwt_secret_key: str = os.getenv("JWT_SECRET_KEY",
                                    "9cd118308c35eb97e43c328d19d8757c601afec94c363b2f35edbcfdfcec99ed")
    jwt_algorithm: str = os.getenv("JWT_ALGORITHM", "HS256")
    jwt_expire_minutes: int = os.getenv("JWT_EXPIRE_MINUTES", 1440)
    jwt_redis_expire_minutes: int = os.getenv("JWT_REDIS_EXPIRE_MINUTES", 30)


class DataBaseSettings(BaseSettings):
    """
    数据库配置
    """
    db_type: Literal["mysql", "dm8"] = os.getenv("DB_TYPE", "mysql")
    db_host: str = os.getenv("DB_HOST", "127.0.0.1")
    db_port: int = os.getenv("DB_PORT", 3306)
    db_username: str = os.getenv("DB_USERNAME", "root")
    db_password: str = os.getenv("DB_PASSWORD", "SHENFAN")
    db_database: str = os.getenv("DB_DATABASE", "finance")
    db_echo: bool = os.getenv("DB_ECHO", True)
    db_max_overflow: int = os.getenv("DB_MAX_OVERFLOW", 10)
    db_pool_size: int = os.getenv("DB_POOL_SIZE", 50)
    db_pool_recycle: int = os.getenv("DB_POOL_RECYCLE", 3600)
    db_pool_timeout: int = os.getenv("DB_POOL_TIMEOUT", 30)


class RedisSettings(BaseSettings):
    """
    Redis配置
    """
    redis_host: str = os.getenv("REDIS_HOST", "172.16.201.19")
    redis_port: int = os.getenv("REDIS_PORT", 6379)
    redis_username: str = os.getenv("REDIS_USERNAME", "")
    redis_password: str = os.getenv("REDIS_PASSWORD", "redis2023")
    redis_database: int = os.getenv("REDIS_DATABASE", 0)


class UploadSettings:
    """
    上传配置
    """

    UPLOAD_PREFIX = os.getenv("UPLOAD_PREFIX", "/profile")
    DEFAULT_ALLOWED_EXTENSION = [
        # 图片
        "bmp",
        "gif",
        "jpg",
        "jpeg",
        "png",
        # office
        "doc",
        "docx",
        "xls",
        "xlsx",
        "pptx",
        "ppt",
        "html",
        "htm",
        "txt",
        # 压缩文件
        "rar",
        "zip",
        "gz",
        "bz2"
        # 视频
        "mp4",
        "avi",
        "rmvb",
        # PDF
        "pdf"
    ]


class CachePathConfig:
    """
    缓存目录配置
    """

    PATH = os.path.join(os.path.abspath(os.getcwd()), os.getenv("CACHE_PATH", "caches"))
    PATHSTR = os.getenv("CACHE_PATH_STR", "caches")


class TuShareStings(BaseSettings):
    """
    tushare token配置
    """
    tushare_token: str = os.getenv("TUSHARE_TOKEN")
    fields: list = [
        "symbol",
        "name",
        "area",
        "industry",
        "market",
        "list_date",
        "fullname",
        "is_hs"
    ]


class GetConfig:
    """
    获取配置
    """

    def __init__(self):
        self.parse_cli_agrs()

    @lru_cache()
    def get_app_config(self):
        """
        获取应用配置
        :return:
        """
        # 实例化应用配置模型
        return AppSettings()

    @lru_cache()
    def get_jwt_config(self):
        """
        获取Jwt配置
        :return:
        """
        # 实例化Jwt配置模型
        return JwtSettings()

    @lru_cache()
    def get_database_config(self):
        """
        获取数据库配置
        :return:
        """
        # 实例化数据库配置模型
        return DataBaseSettings()

    @lru_cache()
    def get_redis_config(self):
        """
        获取redis配置
        :return:
        """
        # 实例化Redis配置模型
        return RedisSettings()

    @lru_cache()
    def get_upload_config(self):
        """
        获取上传文件类型配置
        :return:
        """
        # 实例化上传配置
        return UploadSettings()

    @lru_cache()
    def get_tushare_config(self):
        """
        获取tushare token
        :return:
        """
        return TuShareStings()

    @staticmethod
    def parse_cli_agrs():
        """
        解析命令行参数
        :return:
        """
        if "uvicorn" in sys.argv[0]:
            # 使用unvicorn启动时，命令行参数需按照unvicorn的文档进行配置，无法自定义参数
            pass
        else:
            # 使用argparse定义命令行参数
            parser = argparse.ArgumentParser(description="命令行参数")
            parser.add_argument("--env", type=str, default="", help="运行环境")
            # 解析命令行
            agrs = parser.parse_args()
            # 设置环境变量，如未设置命令行参数，默认APP_ENV为dev
            os.environ["APP_ENV"] = agrs.env if agrs.env else "dev"
        # 读取运行环境
        run_env = os.environ.get("APP_ENV", "")
        # 运行环境未指定是默认加载.env.dev
        env_file = ".env.dev"
        # 运行环境不为空时按命令行参数加载.env文件
        if run_env != "":
            env_file = f".env.{run_env}"
        # 加载配置
        load_dotenv(env_file)


# 实例化配置项类
get_config = GetConfig()
# 应用配置
AppConfig = get_config.get_app_config()
JwtConfig = get_config.get_jwt_config()
DataBaseConfig = get_config.get_database_config()
RedisConfig = get_config.get_redis_config()
UploadConfig = get_config.get_upload_config()
TuSharConfig = get_config.get_tushare_config()

if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="程序名称", description="输入命令行",
                                epilog="description 参数后显示额外的对程序的描述")
    p.add_argument("-f")
    p.add_argument("-d")
    agrs = p.parse_args(["-f=FOOD"])
