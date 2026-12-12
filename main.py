import os
import re
import html
import json
import time
import requests
from datetime import datetime
from dotenv import load_dotenv

from veritabani import (
    veritabani_hazirla,
    tum_anahtarlari_getir,
    duyuru_kaydet,
    duyuru_bildirildi_mi,
    duyuru_bildirildi_isiaretle,
    veritabani_temizle,
)
from kaynaklar.toki_scraper import toki_duyurulari_getir
from kaynaklar.resmi_gazete_scraper import resmi_gazete_duyurulari_getir

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")
DB_YOLU = "toki_gebze.db"


def telegram_mesaj_gonder(mesaj: str) -> bool:
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("   ⚠️ Telegram bilgileri (.env) eksik!")
        return False
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": mesaj,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
        r = requests.post(url, json=payload, timeout=15)
        if r.status_code == 200:
            print("   📲 Telegram bildirimi gönderildi.")
            return True
        else:
            print(f"   ⚠️ Telegram hatası: {r.text}")
    except Exception as e:
        print(f"   ⚠️ Telegram bağlantı hatası: {e}")
    return False


def telegram_kritik_hata_bildir(hata_mesaji: str):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return
    try:
        mesaj = (
            f"⚠️ <b>KRİTİK HATA - TOKİ GEBZE 2000 KONUT BOTU</b>\n\n"
            f"📅 Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"❌ Hata: {html.escape(str(hata_mesaji)[:500])}\n\n"
            f"Lütfen Render veya yerel sunucu loglarını kontrol ediniz."
        )
        requests.post(
            f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
            json={"chat_id": TELEGRAM_CHAT_ID, "text": mesaj, "parse_mode": "HTML", "disable_web_page_preview": True},
            timeout=10,
        )
    except Exception:
        pass


def toki_kart_olustur(duyuru: dict) -> str:
    kurum = html.escape(duyuru.get("kurum", "TOKİ"))
    baslik = html.escape(duyuru.get("baslik", ""))
    link = html.escape(duyuru.get("link", ""))
    detay = html.escape(duyuru.get("detay_metni", "")[:500])

    return (
        f"🏗️ <b>TOKİ GEBZE 2000 KONUT Duyurusu</b>\n\n"
        f"🏛 <b>{kurum}</b>\n"
        f"<i>{baslik}</i>\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"📄 <b>İçerik:</b>\n{detay}\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"🔗 <a href='{link}'>Duyuru Sayfasına Git</a>\n\n"
        f"──────────────────\n"
        f"📡 <i>Kaynak: {duyuru.get('kaynak', 'TOKİ')}</i>"
    )


def calistir():
    baslangic = time.time()
    print(f"\n🚀 TOKİ Gebze 2000 Konut Tarama Başladı: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    veritabani_hazirla()
    veritabani_temizle()

    incelenmisler = tum_anahtarlari_getir()

    toki_duyurular = toki_duyurulari_getir(incelenmis_anahtarlar=incelenmisler)
    rg_duyurular = resmi_gazete_duyurulari_getir(incelenmis_anahtarlar=incelenmisler)

    tum_duyurular = toki_duyurular + rg_duyurular

    bildirilen_sayisi = 0

    for duyuru in tum_duyurular:
        baslik = duyuru.get("baslik", "")
        link = duyuru.get("link", "")
        anahtar = f"{duyuru.get('kaynak')}|{baslik.strip()[:80]}|"

        if anahtar in incelenmisler:
            continue

        if duyuru_bildirildi_mi(anahtar):
            continue

        print(f"\n🔎 İnceleniyor [{duyuru.get('kaynak')}]: {baslik[:60]}...")
        duyuru_kaydet(anahtar, duyuru.get("kaynak"), baslik, link, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))

        kart = toki_kart_olustur(duyuru)
        gonderildi = telegram_mesaj_gonder(kart)

        if gonderildi:
            duyuru_bildirildi_isiaretle(anahtar)
            bildirilen_sayisi += 1

    gecen_sure = round(time.time() - baslangic, 1)
    print(f"\n🏁 Tarama {gecen_sure} saniyede tamamlandı | 📲 Bildirilen: {bildirilen_sayisi}")


if __name__ == "__main__":
    try:
        calistir()
    except Exception as e:
        print(f"❌ KRİTİK HATA: {e}")
        telegram_kritik_hata_bildir(e)
        raise
