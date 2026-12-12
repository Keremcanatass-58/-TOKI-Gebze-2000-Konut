import os
import sys
import json
import time
import threading
import subprocess
from flask import Flask

app = Flask(__name__)

@app.route("/")
def index():
    return "🏗️ TOKİ Gebze 2000 Konut Takip Botu 7/24 Aktif ve Çalışıyor!", 200

def arka_plan_tarayici():
    time.sleep(10)
    while True:
        print("\n⏳ TOKİ Zamanlanmış Tarama Başlatılıyor...", flush=True)
        try:
            subprocess.run([sys.executable, "main.py"], check=True)
        except Exception as e:
            print(f"⚠️ Tarama hatası: {e}", flush=True)

        print("💤 Sonraki tarama için 3 dakika bekleniyor...", flush=True)
        time.sleep(180)

if __name__ == "__main__":
    t = threading.Thread(target=arka_plan_tarayici, daemon=True)
    t.start()

    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
