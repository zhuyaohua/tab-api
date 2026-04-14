"""
# -*- encoding: utf-8 -*-
# !/usr/bin/python3
@File:     snowflake.py
@Author:   shenfan
@Time:     2026/4/9 15:40
"""
import time
import threading


class SnowflakeGenerator:
    """
    雪花算法生成器
    生成64位ID：
    - 1位：符号位，固定为0
    - 41位：时间戳，单位毫秒
    - 10位：机器码，可支持1024台机器
    - 12位：序列号，每毫秒最多生成4096个ID
    """
    
    def __init__(self, machine_id=0):
        """
        初始化雪花算法生成器
        :param machine_id: 机器ID，范围0-1023
        """
        if not 0 <= machine_id <= 1023:
            raise ValueError("机器ID必须在0-1023之间")
        
        self.machine_id = machine_id
        self.sequence = 0
        self.last_timestamp = -1
        self.lock = threading.Lock()
        
        # 位移参数
        self.timestamp_bits = 41
        self.machine_bits = 10
        self.sequence_bits = 12
        
        # 最大值
        self.max_machine_id = -1 ^ (-1 << self.machine_bits)
        self.max_sequence = -1 ^ (-1 << self.sequence_bits)
        
        # 位移量
        self.machine_shift = self.sequence_bits
        self.timestamp_shift = self.sequence_bits + self.machine_bits
        
        # 纪元时间（2020-01-01 00:00:00）
        self.epoch = 1577836800000
    
    def _get_timestamp(self):
        """
        获取当前时间戳（毫秒）
        :return: 时间戳
        """
        return int(time.time() * 1000)
    
    def generate_id(self):
        """
        生成雪花ID
        :return: 雪花ID
        """
        with self.lock:
            timestamp = self._get_timestamp()
            
            # 处理时钟回拨
            if timestamp < self.last_timestamp:
                raise ValueError(f"时钟回拨：{timestamp} < {self.last_timestamp}")
            
            # 同一毫秒内，序列号递增
            if timestamp == self.last_timestamp:
                self.sequence = (self.sequence + 1) & self.max_sequence
                # 序列号用完，等待下一毫秒
                if self.sequence == 0:
                    while timestamp <= self.last_timestamp:
                        timestamp = self._get_timestamp()
            else:
                self.sequence = 0
            
            self.last_timestamp = timestamp
            
            # 组合ID
            snowflake_id = ((timestamp - self.epoch) << self.timestamp_shift) | \
                          (self.machine_id << self.machine_shift) | \
                          self.sequence
            
            return snowflake_id


# 全局雪花算法生成器实例
snowflake = SnowflakeGenerator()
