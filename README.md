# Apple Stock Bot

一个基于 [Playwright](https://playwright.dev/) 的自动化脚本，用来检测 **Apple Store** 上的 iPhone 库存情况。  
支持检测 **“Check another store” 弹窗的 Continue 按钮**，并在有货时通过 **Slack Webhook** 通知你。  

---

## 功能

- 自动打开苹果官网的指定机型页面  
- 定时检测“Check another store”弹窗里的 **Continue 按钮**是否可点击  
- Continue 可点击 → 自动点击进入下一页面  
- Slack Webhook 推送提醒（可选）  
- 本地持久化浏览器会话（避免重复登录）  

---

## 安装

### 1. 克隆项目
```bash
git clone https://github.com/<your-username>/apple-stock-bot.git
cd apple-stock-bot
```

### 2. 安装依赖
```bash
pip install -r requirements.txt
python -m playwright install
```

### 3. 配置环境变量
复制 `.env.example` 为 `.env`，并根据需要修改：
```bash
cp .env.example .env
```

在 `.env` 文件中填写：
- `PRODUCT_URL` → 你要监控的 iPhone 最终配置页面链接  
- `SLACK_WEBHOOK_URL` → 你的 Slack Incoming Webhook 地址（可选）  
- `STORE_SEARCH` → 门店邮编或 suburb（例如 3032）  

---

## 使用

运行脚本：
```bash
python apple_stock_bot.py
```

运行效果：
- 如果 Continue 按钮不可点 → 打印提示并继续轮询  
- 如果 Continue 按钮可点 → 自动点击，并发送提醒到 Slack  

---

## 环境变量说明

| 变量名                   | 说明 |
|--------------------------|------|
| `PRODUCT_URL`            | 必填，iPhone 商品最终配置页面链接 |
| `SLACK_WEBHOOK_URL`      | 可选，Slack Webhook 地址，留空则不推送 |
| `CHECK_INTERVAL_SECONDS` | 可选，检测间隔，默认 60 秒 |
| `USER_DATA_DIR`          | 可选，浏览器数据目录，默认 `./apple_profile` |
| `WATCH_CONTINUE`         | 是否启用 Continue 检测（1=启用，0=禁用） |
| `STORE_SEARCH`           | 门店搜索邮编或 suburb（例如 3032） |

---

## 注意事项

- **不要上传 `.env` 文件**，它包含你的私密信息（Webhook）。  
- `.env.example` 可以提交，方便他人参考。  
- `apple_profile/` 文件夹只在本地使用，用于保存浏览器会话，不要上传到 GitHub。  

---

## License
MIT
