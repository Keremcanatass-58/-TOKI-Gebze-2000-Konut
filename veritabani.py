import sqlite3
from datetime import datetime

DB_ADI = "toki_gebze.db"

def veritabani_hazirla():
    conn = sqlite3.connect(DB_ADI, timeout=30)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=30000")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS duyurular (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            duyuru_anahtari TEXT UNIQUE,
            kaynak TEXT,
            baslik TEXT,
            link TEXT,
            tarih TEXT,
            durum TEXT,
            bildirildi INTEGER DEFAULT 0,
            kayit_tarihi TEXT
        )
    """)
    conn.commit()
    conn.close()

def tum_anahtarlari_getir() -> set:
    conn = sqlite3.connect(DB_ADI, timeout=30)
    cursor = conn.cursor()
    cursor.execute("SELECT duyuru_anahtari FROM duyurular")
    sonuclar = {row[0] for row in cursor.fetchall()}
    conn.close()
    return sonuclar

def duyuru_kaydet(anahtar: str, kaynak: str, baslik: str, link: str, tarih: str, durum: str = "YENI"):
    conn = sqlite3.connect(DB_ADI, timeout=30)
    cursor = conn.cursor()
    simdi = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cursor.execute("""
        INSERT OR IGNORE INTO duyurular
        (duyuru_anahtari, kaynak, baslik, link, tarih, durum, kayit_tarihi)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (anahtar, kaynak, baslik, link, tarih, durum, simdi))
    conn.commit()
    conn.close()

def duyuru_bildirildi_mi(anahtar: str) -> bool:
    conn = sqlite3.connect(DB_ADI, timeout=30)
    cursor = conn.cursor()
    cursor.execute("SELECT bildirildi FROM duyurular WHERE duyuru_anahtari = ?", (anahtar,))
    sonuc = cursor.fetchone()
    conn.close()
    return sonuc is not None and sonuc[0] == 1

def duyuru_bildirildi_isiaretle(anahtar: str):
    conn = sqlite3.connect(DB_ADI, timeout=30)
    cursor = conn.cursor()
    cursor.execute("UPDATE duyurular SET bildirildi = 1 WHERE duyuru_anahtari = ?", (anahtar,))
    conn.commit()
    conn.close()

def veritabani_temizle(gun: int = 30):
    conn = sqlite3.connect(DB_ADI, timeout=30)
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM duyurular
        WHERE bildirildi = 1
          AND kayit_tarihi < date('now', ?)
    """, (f'-{gun} day',))
    silinen = cursor.rowcount
    conn.commit()
    conn.close()
    if silinen:
        print(f"🗑 Veritabanı temizlendi: {silinen} eski kayıt silindi.")
