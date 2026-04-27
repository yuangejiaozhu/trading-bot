# 多策略交易信号分析系统

## 安装步骤

### 1. 安装 Python
- 下载: https://www.python.org/downloads/
- 安装时勾选 "Add Python to PATH"

### 2. 安装依赖
打开命令行，运行:
```
pip install -r requirements.txt
```

### 3. 运行程序
```
python trading_strategy.py
```

## 使用方法

### 命令行模式
```bash
# Scalper扫描 (4H + 15M)
python trading_strategy.py --scalp

# 回测单个品种
python trading_strategy.py --backtest XAUUSD

# 回测所有品种
python trading_strategy.py --backtest-all

# 日线扫描
python trading_strategy.py --scan
```

### 菜单模式
双击 `trading_strategy.py` 文件，会显示菜单:
- 1-5: Scalper 多时间框架扫描
- 6-7: 回测模式
- 8-9: 其他模式

## 策略说明

### 10个买入策略
1. MA金叉 (MA20 > MA50)
2. RSI超卖 (RSI < 30)
3. MACD金叉
4. 价格低于布林带下轨
5. SMC结构突破
6. ICT订单块
7. ICT FVG (公允价值缺口)
8. 流动性扫荡低点
9. 做市商买入模型
10. 止损猎取买入

### 过滤条件 (提高胜率)
- RSI < 60 (买入) / RSI > 40 (卖出)
- 价格 < 布林带中轨+1% (买入)
- 成交量 > 20日均量 × 1.2

### 止损止盈
- SL = 1 × ATR
- TP1 = 2 × ATR (R:R 1:2)
- TP2 = 4 × ATR (R:R 1:4)

## 支持品种

| 类别 | 品种 |
|------|------|
| 美股 | AAPL, GOOGL, MSFT, TSLA, NVDA, AMZN, META |
| 指数 | SPX, NASDAQ, DJI |
| 外汇 | EURUSD, GBPUSD, USDJPY |
| 商品 | XAUUSD, XAGUSD, USOIL |
| 加密 | BTCUSD, ETHUSD |

## TradingView 数据 (可选)
如果要用 TradingView 数据:
1. 注册 TradingView 账号
2. 在代码中修改第 29 行的用户名和密码

## 回测结果 (XAUUSD 15分钟)
- 交易: 30笔
- 胜率: 40%
- 盈亏比: 2.30
- 盈利因子: 1.54

---
祝交易顺利!
