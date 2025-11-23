@echo off
echo 正在重建数据库...
echo.

echo 1. 停止并删除现有容器和数据卷...
docker-compose down -v

echo.
echo 2. 启动新的数据库容器...
docker-compose up -d

echo.
echo 3. 等待数据库就绪...
timeout /t 10 /nobreak

echo.
echo 4. 应用触发器修复...
type database\fix_trigger.sql | docker exec -i detective_game_db psql -U postgres -d detective_game

echo.
echo 数据库重建完成！
echo.
pause
