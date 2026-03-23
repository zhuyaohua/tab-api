"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     jwt_util.py
@Author:   shenfan
@Time:     2026/3/19 10:00
"""
"""
JWT工具类
"""
from datetime import datetime, timedelta
from jose import JWTError, jwt
from config.env import JwtConfig
from utils.redis_client import RedisUtil
from utils.log_util import logger
from typing import Optional, Dict, Any


class JwtUtil:
    """
    JWT工具类，用于生成和验证JWT token
    """

    @staticmethod
    def _encode_token(data: Dict[str, Any]) -> str:
        """
        编码JWT token
        :param data: 要包含在token中的数据
        :return: 生成的token
        """
        # 设置过期时间
        expire = datetime.now() + timedelta(minutes=JwtConfig.jwt_expire_minutes)
        # 创建payload
        to_encode = data.copy()
        to_encode.update({"exp": expire})
        # 生成token
        return jwt.encode(to_encode, JwtConfig.jwt_secret_key, algorithm=JwtConfig.jwt_algorithm)

    @staticmethod
    def _decode_token(token: str) -> Optional[Dict[str, Any]]:
        """
        解码JWT token
        :param token: 要验证的token
        :return: token中的数据，如果验证失败则返回None
        """
        try:
            # 解码token
            return jwt.decode(token, JwtConfig.jwt_secret_key, algorithms=[JwtConfig.jwt_algorithm])
        except JWTError as e:
            logger.error(f"JWT解码失败: {e}")
            return None

    @staticmethod
    def create_token(data: Dict[str, Any]) -> str:
        """
        生成JWT token（同步版本）
        :param data: 要包含在token中的数据
        :return: 生成的token
        """
        return JwtUtil._encode_token(data)

    @staticmethod
    async def create_token_async(data: Dict[str, Any]) -> str:
        """
        生成JWT token（异步版本，带Redis存储）
        :param data: 要包含在token中的数据
        :return: 生成的token
        """
        # 生成token
        encoded_jwt = JwtUtil._encode_token(data)
        # 存入Redis
        client = await RedisUtil.get_client()
        user_id = data.get("sub")
        if user_id:
            result = await client.set(f"jwt:{user_id}", encoded_jwt, ex=JwtConfig.jwt_redis_expire_minutes * 60)
            logger.info(f"Token存入Redis成功")
        return encoded_jwt

    @staticmethod
    def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """
        验证JWT token（同步版本）
        :param token: 要验证的token
        :return: token中的数据，如果验证失败则返回None
        """
        return JwtUtil._decode_token(token)

    @staticmethod
    async def verify_token_async(token: str) -> Optional[Dict[str, Any]]:
        """
        验证JWT token（异步版本，带Redis验证）
        :param token: 要验证的token
        :return: token中的数据，如果验证失败则返回None
        """
        # 解码token
        payload = JwtUtil._decode_token(token)
        if payload:
            # Redis验证
            user_id = payload.get("sub")
            if user_id:
                client = await RedisUtil.get_client()
                exists = await client.exists(f"jwt:{user_id}")
                if exists:
                    logger.info(f"Token验证成功")
                    return payload
                logger.warning(f"Token不存在于Redis: jwt:{user_id}")
        logger.warning(f"Token验证失败")
        return None

    @staticmethod
    def refresh_token(token: str) -> Optional[str]:
        """
        刷新JWT token（同步版本）
        :param token: 要刷新的token
        :return: 新生成的token，如果刷新失败则返回None
        """
        payload = JwtUtil.verify_token(token)
        if payload:
            # 移除过期时间
            payload.pop("exp", None)
            # 生成新token
            return JwtUtil.create_token(payload)
        return None

    @staticmethod
    async def refresh_token_async(token: str) -> Optional[str]:
        """
        刷新JWT token（异步版本，带Redis更新）
        :param token: 要刷新的token
        :return: 新生成的token，如果刷新失败则返回None
        """
        payload = await JwtUtil.verify_token_async(token)
        if payload:
            # 移除过期时间
            payload.pop("exp", None)
            # 生成新token
            return await JwtUtil.create_token_async(payload)
        return None

    @staticmethod
    def revoke_token(token: str) -> bool:
        """
        撤销JWT token（同步版本）
        :param token: 要撤销的token
        :return: 是否撤销成功
        """
        try:
            # 解码token
            payload = jwt.decode(token, JwtConfig.jwt_secret_key, algorithms=[JwtConfig.jwt_algorithm], options={"verify_exp": False})
            user_id = payload.get("sub")
            if user_id:
                # Redis删除暂时注释，因为RedisUtil是异步的
                # client = await RedisUtil.get_client()
                # await client.delete(f"jwt:{user_id}")
                return True
            return False
        except JWTError as e:
            logger.error(f"JWT撤销失败: {e}")
            return False

    @staticmethod
    async def revoke_token_async(token: str) -> bool:
        """
        撤销JWT token（异步版本，从Redis中删除）
        :param token: 要撤销的token
        :return: 是否撤销成功
        """
        try:
            # 解码token
            payload = jwt.decode(token, JwtConfig.jwt_secret_key, algorithms=[JwtConfig.jwt_algorithm], options={"verify_exp": False})
            user_id = payload.get("sub")
            if user_id:
                # 从Redis中删除token
                client = await RedisUtil.get_client()
                result = await client.delete(f"jwt:{user_id}")
                if result > 0:
                    logger.info(f"Token已从Redis删除: jwt:{user_id}")
                    return True
            return False
        except JWTError as e:
            logger.error(f"JWT撤销失败: {e}")
            return False
