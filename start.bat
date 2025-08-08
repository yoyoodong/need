@echo off
echo 需求信号分析系统启动脚本

rem 确保目录存在
if not exist logs mkdir logs
if not exist exports mkdir exports

echo 正在生成关键词组合...
python keyword_generator.py

echo 启动Web服务...
python main.py

pause 