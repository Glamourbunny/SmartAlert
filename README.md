# SmartAlert 智能理财提醒

帮助用户发现低风险套利机会的提醒工具。

## 功能特性

- **ETF价格监控** - 监控A股ETF价格，自定义阈值提醒
- **国债逆回购监控** - 实时监控逆回购收益，季末/年终高收益时段标记
- **可转债打新提醒** - 提前获知即将发行的可转债

## 环境要求

- Python 3.8+
- Windows / Linux / macOS

## 安装

```bash
# 克隆项目
git clone https://github.com/your-username/smart-alert.git
cd smart-alert

# 创建虚拟环境 (可选)
python -m venv venv
source venv/bin/activate  # Linux/macOS
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

## 配置

编辑 `config.json` 文件：

```json
{
    "etf": {
        "watch_list": ["510300", "159915"],
        "price_alerts": {
            "510300": {"high": 4.0, "low": 3.5}
        }
    },
    "repo": {
        "min_rate": 3.0
    },
    "cb": {
        "remind_days_before": 3
    },
    "notification": {
        "feishu_webhook": "https://open.feishu.cn/open-apis/bot/v2/hook/xxx",
        "qq_group_id": "123456789"
    }
}
```

### 配置说明

| 配置项 | 说明 |
|--------|------|
| `etf.watch_list` | 监控的ETF代码列表 |
| `etf.price_alerts` | 各ETF的价格阈值 |
| `repo.min_rate` | 国债逆回购提醒阈值(%) |
| `cb.remind_days_before` | 可转债发行前几天提醒 |
| `notification.feishu_webhook` | 飞书Webhook地址 |
| `notification.qq_group_id` | QQ群号(需要Go-CQHTTP) |

### 获取飞书Webhook

1. 创建飞书群聊
2. 添加群机器人"自定义机器人"
3. 复制Webhook地址

### 获取QQ通知 (可选)

需要部署 [Go-CQHTTP](https://github.com/Mrs4s/go-cqhttp)：

1. 下载并配置Go-CQHTTP
2. 设置HTTP API地址和群号
3. 在config.json中配置

## 使用

```bash
# 运行主程序
python src/main.py
```

### 运行模式

- **前台运行**: 直接运行，查看实时日志
- **后台运行**: 使用nohup或systemd

```bash
# Linux后台运行
nohup python src/main.py > output.log 2>&1 &
```

## 目录结构

```
smart-alert/
├── config.json          # 配置文件
├── requirements.txt     # Python依赖
├── README.md            # 说明文档
├── src/
│   ├── main.py          # 主程序入口
│   ├── fetcher/         # 数据获取模块
│   │   ├── etf_fetcher.py
│   │   ├── repo_fetcher.py
│   │   └── cb_fetcher.py
│   ├── notifier/        # 通知模块
│   │   ├── feishu_notifier.py
│   │   └── qq_notifier.py
│   └── scheduler/       # 调度模块
│       └── scheduler.py
└── logs/                # 日志目录
```

## 数据源

- [akshare](https://akshare.akfamily.xyz/) - 开源金融数据库

## 常见问题

### Q: akshare获取数据失败？
A: 检查网络连接，部分API可能需要代理。

### Q: 飞书通知收不到？
A: 确认Webhook地址正确，机器人是否有发言权限。

### Q: 如何修改检查间隔？
A: 编辑config.json中的check_interval配置。

## 风险提示

- 本工具仅提供信息提醒，不构成投资建议
- 理财有风险，投资需谨慎
- 请根据自身情况选择合适的投资策略

## 许可证

MIT License
