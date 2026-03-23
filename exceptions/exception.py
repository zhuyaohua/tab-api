"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     exception.py
@Author:   shenfan
@Time:     2026/2/2 15:50
"""


class LoginException(Exception):
    """
    自自定义登录异常类
    """

    def __int__(self, data: str = None, message: str = None):
        self.data = data
        self.message = message


class AuthException(Exception):
    """
    自定义令牌异常AuthException
    """

    def __init__(self, data: str = None, message: str = None):
        self.data = data
        self.message = message


class PermissionException(Exception):
    """
    自定义权限PermissionException
    """
    def __init__(self, data: str = None, message: str = None):
        self.data = data
        self.message = message


class ServiceException(Exception):
    """
    自定义服务异常ServiceException
    """
    def __init__(self, data:str = None, message: str= None):
        self.data = data
        self.message = message


class ServiceWarning(Exception):
    """
    自定义服务告警ServiceWarning
    """
    def __init__(self, data: str = None, message: str = None):
        self.data = data
        self.message = message


class ModelValidatorException(Exception):
    """
    自定义模型校验异常ModelValidatorException
    """
    def __init__(self, data: str = None, message: str = None):
        self.data = data
        self.message = message

