import os
import sys
import time
import re
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import requests

ANA_DIZIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ANA_DIZIN not in sys.path:
    sys.path.insert(0, ANA_DIZIN)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

# Kullanıcı tarafından belirtilen 3 TOKİ sayfası
TOKI_URLLERI = [
    "https://www.toki.gov.tr/satis/tr/duyurular",
    "https://www.toki.gov.tr/ihale-tarihleri",
    "https://www.toki.gov.tr/degerlendirme-asamasindaki-ihaleler"
]

# Gebze / Kocaeli / 2000 konut / TOKİ ile ilgili anahtar kelimeler
TOKI_ANAHTARLAR = [
    "gebze", "kocaeli", "2000 konut", "500 bin konut", "toki konut",
    "konut alımı", "konut satışı", "ev sahibi ol", "konut başvurusu",
    "toki", "türkiye cumhuriyeti konut idaresi"
]

def _temizle_metin(metin: str) -> str:
    return re.sub(r"\s+", " ", metin or "").strip()

def toki_duyurulari_getir(incelenmis_anahtarlar: set = None) -> list[dict]:
    incelenmis_anahtarlar = incelenmis_anahtarlar or set()
    bulunanlar = []

    print("🏗️ TOKİ Resmi Sitesi (3 Kaynak Sayfa) taranıyor...")

    for url in TOKI_URLLERI:
        for deneme in range(2):
            try:
                r = requests.get(url, headers=HEADERS, timeout=15)
                if r.status_code != 200:
                    break

                soup = BeautifulSoup(r.text, "html.parser")
                links = soup.find_all("a", href=True)

                for a in links:
                    baslik = _temizle_metin(a.get_text(" ", strip=True))
                    href = a["href"]

                    if len(baslik) < 8:
                        continue

                    kucuk = baslik.lower()

                    if not any(k in kucuk for k in TOKI_ANAHTARLAR):
                        continue

                    tam_link = urljoin(url, href)
                    anahtar = f"TOKI|{baslik[:90]}|"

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
                        "kaynak": "TOKİ Resmi",
                        "kurum": "Türkiye Cumhuriyeti Konut İdaresi Başkanlığı",
                        "baslik": baslik[:160],
                        "link": tam_link,
                        "detay_metni": detay_metni,
                        "dosya_baytlari": None,
                        "dosya_adi": ""
                    })

                    break
                break
            except Exception:
                time.sleep(2)
                continue

    print(f"⚡ TOKİ taramasından {len(bulunanlar)} yeni aday duyuru bulundu.")
    return bulunanlar
