#!/bin/bash

# 需求信号分析系统启动脚本

# 确保目录存在
mkdir -p logs exports

# 生成关键词
echo "正在生成关键词组合..."
python keyword_generator.py

# 启动Web服务
echo "启动Web服务..."
python main.py 