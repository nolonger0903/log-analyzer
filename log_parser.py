# 导入日志模块，用于程序运行信息打印
import logging
# 从dataclasses导入数据类装饰器，快速定义数据结构体
from dataclasses import dataclass
# 导入类型注解：Optional代表可为空、List代表列表
from typing import Optional, List

# 注意：不再在此处调用 logging.basicConfig，交由调用方（如 main.py）统一配置

# dataclass装饰器：自动生成__init__等构造代码，用来存放统计数据
@dataclass
class LogStats:
    """日志统计结果数据类：存储三种日志的计数值"""
    info: int      # INFO日志条数，整型
    warning: int   # WARNING日志条数，整型
    error: int     # ERROR日志条数，整型

# 日志分析主类
class LogAnalyzer:
    # 构造初始化方法，接收日志文件路径字符串
    def __init__(self, file_path: str):
        # 将传入的文件路径保存为实例属性，全类所有方法都可调用
        self.file_path: str = file_path
        # 解析结果缓存：避免重复 I/O
        self._stats: Optional[LogStats] = None
        self._errors: Optional[List[str]] = None

    # 日志解析方法，返回LogStats对象或None（Optional）
    def parse(self) -> Optional[LogStats]:
        """解析日志，成功返回LogStats实例，文件异常/空文件返回None。
        结果会缓存到 self._stats，重复调用直接返回缓存值。"""
        # 如果已经解析过，直接返回缓存结果
        if self._stats is not None:
            logging.debug(f"使用缓存的解析结果: {self.file_path}")
            return self._stats

        # 打印日志：提示开始解析当前文件
        logging.info(f"开始分析日志文件: {self.file_path}")
        # 初始化计数字典，三种日志初始数量全为0
        counts = {"INFO": 0, "WARNING": 0, "ERROR": 0}
        # 同时收集 ERROR 行，避免 get_errors() 再次读取文件
        error_lines: List[str] = []

        try:
            # with上下文打开文件，自动关闭，编码utf-8
            with open(self.file_path, "r", encoding="utf-8") as f:
                # 一次性读取文件所有行存入列表
                lines = f.readlines()
                # 判断：文件无任何内容（空文件）
                if not lines:
                    logging.info("日志文件为空")
                    # 空文件缓存空列表后返回None
                    self._errors = []
                    return None
                # 循环遍历文件每一行
                for line in lines:
                    # 保留原始行文本（去换行），用于错误收集
                    stripped = line.strip()
                    # 去除后是空字符串则跳过当前循环
                    if not stripped:
                        continue
                    # 以空格分割单行文本，拆分成列表
                    parts = stripped.split()
                    # 分割后元素≥3个才存在日志级别字段
                    if len(parts) >= 3:
                        # 第三个元素是日志级别
                        level = parts[2]
                        # 级别在统计字典内，对应数值+1
                        if level in counts:
                            counts[level] += 1
                        # 如果是 ERROR 级别，同时收集整行
                        if level == "ERROR":
                            error_lines.append(stripped)
            # 解析完成打印日志
            logging.info("日志分析完成")
            # 缓存错误行列表
            self._errors = error_lines
            # 封装统计数字为LogStats对象，缓存后返回
            self._stats = LogStats(
                info=counts["INFO"],
                warning=counts["WARNING"],
                error=counts["ERROR"]
            )
            return self._stats
        # 捕获文件不存在异常
        except FileNotFoundError:
            logging.error(f"文件不存在: {self.file_path}")
            self._errors = []
            # 异常场景返回None（不缓存 _stats，允许重试）
            return None

    # 生成文本汇总报告，返回字符串
    def get_summary(self) -> str:
        """生成格式化的日志统计报告字符串。
        优先使用缓存的 _stats，避免重复解析文件。"""
        # 优先使用缓存，未缓存时触发一次解析
        stats: Optional[LogStats] = self._stats if self._stats is not None else self.parse()
        # 解析失败（None），返回错误提示文本
        if stats is None:
            return "无法生成报告：文件不存在或为空"
        # 拼接多行报告文本并返回
        return (
            f"Log Analysis Report\n"
            f"File: {self.file_path}\n"
            f"INFO: {stats.info}\n"
            f"WARNING: {stats.warning}\n"
            f"ERROR: {stats.error}"
        )

    # 提取所有ERROR行，返回字符串列表
    def get_errors(self) -> List[str]:
        """搜集所有ERROR级别日志整行，返回列表。
        优先使用缓存的 _errors，避免重复读取文件。"""
        # 如果缓存中有错误列表，直接返回
        if self._errors is not None:
            return self._errors
        # 否则触发一次解析（parse() 会同时填充 _errors）
        self.parse()
        # 返回搜集到的错误行列表（无数据/异常返回空列表）
        return self._errors if self._errors is not None else []