#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
需求信号分析系统主程序入口
"""

import os
import argparse
import logging
from datetime import datetime

from api import app
from keyword_generator import generate_keywords
from spider_controller import SpiderController
from config import DEFAULT_LLM_MODEL

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f"logs/app_{datetime.now().strftime('%Y%m%d')}.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def ensure_directories():
    """确保必要的目录存在"""
    directories = ['logs', 'exports']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            logger.info(f"创建目录: {directory}")

def parse_arguments():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(description='需求信号分析系统')
    parser.add_argument('--generate-keywords', action='store_true', help='生成关键词组合')
    parser.add_argument('--crawl', action='store_true', help='启动爬虫')
    parser.add_argument('--model', type=str, default=DEFAULT_LLM_MODEL, help='使用的LLM模型')
    parser.add_argument('--workers', type=int, default=3, help='爬虫线程数')
    parser.add_argument('--port', type=int, default=5000, help='Web服务端口')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='Web服务主机')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    return parser.parse_args()

def main():
    """主函数"""
    # 确保必要的目录存在
    ensure_directories()
    
    # 解析命令行参数
    args = parse_arguments()
    
    # 根据参数执行相应操作
    if args.generate_keywords:
        logger.info("开始生成关键词组合...")
        keywords = generate_keywords()
        logger.info(f"成功生成 {len(keywords)} 个关键词组合")
    
    if args.crawl:
        logger.info(f"开始爬取数据，使用模型: {args.model}, 线程数: {args.workers}")
        controller = SpiderController()
        results = controller.process_and_judge(model=args.model, max_workers=args.workers)
        logger.info(f"爬取完成，共获取 {len(results)} 条需求信号")
    
    # 启动Web服务
    logger.info(f"启动Web服务，地址: {args.host}:{args.port}, 调试模式: {args.debug}")
    app.run(host=args.host, port=args.port, debug=args.debug)

if __name__ == "__main__":
    main() 