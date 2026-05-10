import os
import time
import logging
import requests
import statistics
from binance.client import Client
from binance.exceptions import BinanceAPIException
from dotenv import load_dotenv

# 1. CARREGAR CONFIGURAÇÕES DO ARQUIVO .env
load_dotenv()
API_KEY = os.getenv("BINANCE_API_KEY")
API_SECRET = os.getenv("BINANCE_API_SECRET")
TOKEN = os.getenv("TELEGRAM_TOKEN")
CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# Configuração de logs profissional
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')

client = Client(API_KEY, API_SECRET)
SYMBOL, BRL_AMOUNT, in_pos = "BTCBRL", 35, False
highest_price = 0

def msg(t):
    try:
        # LINK CORRIGIDO E BLINDADO
        url = f"https://telegram.org{TOKEN}/sendMessage?chat_id={CHAT_ID}&text={t}"
        requests.get(url, timeout=5)
    except Exception as e:
        logging.error(f"Erro Telegram: {e}")

print("\n--- 🌲 SOLITÁRIO CERNE v2.0: TURBO ---")
msg("✅ CERNE v2.0 ONLINE!\nSegurança profissional e Inteligência Estatística.")

while True:
    try:
        # Sincronização de tempo blindada
        client.timestamp_offset = client.get_server_time()['serverTime'] - int(time.time() * 1000)
        
        p = float(client.get_symbol_ticker(symbol=SYMBOL)["price"])
        k = client.get_klines(symbol=SYMBOL, interval='5m', limit=15)
        
        # O Claude sugeriu usar o fechamento (index 4) para ser mais preciso
        closes = [float(x[4]) for x in k]
        ma = statistics.mean(closes)
        mediana = statistics.median(closes)

        # Lógica de Compra (Bote)
        if not in_pos and p > ma and p > mediana:
            client.order_market_buy(symbol=SYMBOL, quoteOrderQty=BRL_AMOUNT)
            in_pos = True
            highest_price = p
            msg(f"🚀 BOTE v2.0! Comprei BTC @ R$ {p}")

        # Trailing Stop Inteligente
        elif in_pos:
            if p > highest_price:
                highest_price = p
            
            stop_venda = highest_price * 0.996 # Saída se cair 0.4% do topo
            
            print(f"📈 BTC: R$ {p} | Alvo Venda: R$ {stop_venda:.2f}")

            if p < stop_venda or p < ma:
                bal = float(client.get_asset_balance(asset='BTC')['free'])
                if bal > 0.00001:
                    client.order_market_sell(symbol=SYMBOL, quantity=bal)
                    in_pos = False
                    msg(f"💰 LUCRO NO BOLSO! Vendi BTC @ R$ {p}")
        else:
            print(f"📊 BTC: R$ {p} | MA: {ma:.2f} | Aguardando...")

        time.sleep(15)

    except Exception as e:
        logging.error(f"⚙️ Reconectando: {e}")
        time.sleep(20)
