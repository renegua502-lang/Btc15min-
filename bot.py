import os
import requests

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(
        url,
        json={"chat_id": CHAT_ID, "text": msg, "parse_mode": "Markdown"},
        timeout=10
    )

def calc_ema(prices, period):
    k = 2 / (period + 1)
    ema = prices[0]
    for p in prices[1:]:
        ema = p * k + ema * (1 - k)
    return ema

def main():
    # Obtener últimas 20 velas de 15 min de BTC-USD en Coinbase
    url = "https://api.exchange.coinbase.com/products/BTC-USD/candles?granularity=900"
    resp = requests.get(url, timeout=10).json()
    candles = resp[:20][::-1]

    cum_pv, cum_vol = 0.0, 0.0
    closes = []
    for c in candles:
        low, high, close, vol = c[1], c[2], c[4], c[5]
        typical_price = (high + low + close) / 3.0
        cum_pv += typical_price * vol
        cum_vol += vol
        closes.append(close)

    vwap = cum_pv / cum_vol if cum_vol > 0 else closes[-1]
    ema9 = calc_ema(closes, 9)
    ema21 = calc_ema(closes, 21)
    last_close = closes[-1]
    prev_close = closes[-2]

    signal = None
    if last_close > vwap and ema9 > ema21 and last_close > prev_close:
        signal = "🟢 SUBE (YES / UP)"
    elif last_close < vwap and ema9 < ema21 and last_close < prev_close:
        signal = "🔴 BAJA (NO / DOWN)"

    if signal:
        msg = (
            f"⚡ *ALERTA BTC 15M (Kalshi)*\n"
            f"Señal: *{signal}*\n"
            f"Precio BTC: `${last_close:,.2f}`\n"
            f"VWAP: `${vwap:,.2f}` | EMA9: `${ema9:,.2f}`\n"
            f"🎯 Entrada objetivo: *60¢ – 70¢* (TP rápido 65¢–85¢+)"
        )
        send_telegram(msg)
        print(f"Alerta enviada: {signal}")
    else:
        print(f"Sin señal clara | BTC: ${last_close:,.2f} | VWAP: ${vwap:,.2f}")

if __name__ == "__main__":
    main()
  
