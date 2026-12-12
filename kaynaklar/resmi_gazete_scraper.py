import os
import sys
import time
from datetime import datetime, timedelta
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import requests

ANA_DIZIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ANA_DIZIN not in sys.path:
    sys.path.insert(0, ANA_DIZIN)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0",
}

# TOKİ ile ilgili anahtar kelimeler (Resmî Gazete'de aranacak)
RG_ANAHTARLAR = [
    "toki", "konut idaresi", "gebze", "kocaeli", "2000 konut", "500 bin konut",
    "konut alımı", "konut satışı", "ev sahibi ol", "türkiye cumhuriyeti konut"
]

def _temizle_metin(metin: str) -> str:
    return re.sub(r"\s+", " ", metin or "").strip() if metin else ""

import re

def resmi_gazete_duyurulari_getir(incelenmis_anahtarlar: set = None) -> list[dict]:
    incelenmis_anahtarlar = incelenmis_anahtarlar or set()
    bulunanlar = []
    bugun = datetime.now()
    dun = bugun - timedelta(days=1)

    print("📰 Resmî Gazete (TOKİ Duyuruları) taranıyor...")

    aday_urller = [
        f"https://www.resmigazete.gov.tr/ilanlar/eskiilanlar/{bugun.strftime('%Y')}/{bugun.strftime('%m')}/{bugun.strftime('%Y%m%d')}-4.htm",
        f"https://www.resmigazete.gov.tr/ilanlar/eskiilanlar/{dun.strftime('%Y')}/{dun.strftime('%m')}/{dun.strftime('%Y%m%d')}-4.htm",
        "https://www.resmigazete.gov.tr/"
    ]

    try:
        r = requests.get(aday_urller[2], headers=HEADERS, timeout=15)
        if r.status_code != 200:
            print("ℹ️ Resmî Gazete ana sayfasına erişilemedi.")
            return []
    except Exception as e:
        print(f"ℹ️ Resmî Gazete sunucusuna erişilemedi: {e}")
        return []

    try:
        soup = BeautifulSoup(r.text, "html.parser")
        links = soup.find_all("a", href=True)

        for a in links:
            baslik = _temizle_metin(a.get_text(" ", strip=True))
            href = a["href"]

            if len(baslik) < 10:
                continue

            kucuk = baslik.lower()

            if not any(k in kucuk for k in RG_ANAHTARLAR):
                continue

            tam_link = urljoin("https://www.resmigazete.gov.tr", href)
            anahtar = f"Resmi Gazete|{baslik[:90]}|"

            if anahtar in incelenmis_anahtarlar:
                continue

            detay_metni = ""
            try:
                detay_r = requests.get(tam_link, headers=HEADERS, timeout=10)
                if detay_r.status_code == 200:
                    detay_soup = BeautifulSoup(detay_r.text, "html.parser")
                    detay_metni = _temizle_metin(detay_soup.get_text(" ", strip=True))[:1500]
            except Exception:
                pass

            bulunanlar.append({
                "kaynak": "Resmî Gazete",
                "kurum": "Türkiye Cumhuriyeti Resmî Gazete",
                "baslik": baslik[:160],
                "link": tam_link,
                "detay_metni": detay_metni,
                "dosya_baytlari": None,
                "dosya_adi": ""
            })

            break # En fazla 1 yeni ilan
    except Exception as e:
        print(f"⚠️ Resmî Gazete tarama hatası: {e}")

    print(f"⚡ Resmî Gazete'den {len(bulunanlar)} yeni aday duyuru bulundu.")
    return bulunanlar
