
使用指南

场景
你想在苹果商店上等某个具体机型现货 只要有货立即把它加入购物袋 并立刻提醒你去处理

思路
用 Playwright 打开苹果最终配置完成的商品页面
定时检查是否出现 Add to Bag 按钮且可点击
若可点击就点击并检测是否出现加入成功提示
成功后通过 Slack Webhook 给你发通知 同时保留浏览器会话 你直接在已打开的窗口完成结账

准备
安装依赖
pip install -r requirements.txt
python -m playwright install

创建 .env 文件
复制 .env.example 并填写
PRODUCT_URL 你的目标机型最终页面链接
SLACK_WEBHOOK_URL 可选 用于发通知
CHECK_INTERVAL_SECONDS 可选 轮询间隔秒
USER_DATA_DIR 可选 本地会话目录 方便保留购物袋

运行
python apple_stock_bot.py

重要说明
请确保 PRODUCT_URL 指向你已经完成配置的最终页面
例如 颜色 容量 型号 都已经在链接中确定
脚本不会替你逐步点选配置
苹果可能会有队列 验证 或者风控 如果遇到排队页面 脚本会等待下次再试
请遵守苹果网站的使用条款
