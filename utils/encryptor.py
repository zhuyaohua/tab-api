"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     encryptor.py
@Author:   shenfan
@Time:     2026/2/6 16:22
"""
from gmssl import sm2, sm3, sm4, func
from typing import Union
import base64
import json
import random
import time


class Encryptor:
    """
    加密工具类
    """
    
    @staticmethod
    def sm3_encrypt(data: str) -> str:
        """
        SM3加密
        :param data: 待加密数据
        :return: 加密结果
        """
        data_list = func.bytes_to_list(data.encode('utf-8'))
        return sm3.sm3_hash(data_list)
    
    @staticmethod
    def verify_sm3(data: str, hash_value: str) -> bool:
        """
        验证SM3哈希值
        :param data: 原始数据
        :param hash_value: 哈希值
        :return: 是否匹配
        """
        return Encryptor.sm3_encrypt(data) == hash_value


