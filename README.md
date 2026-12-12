TOKI-Gebze-2000-Konut
====================

TOKİ Gebze 2000 Konut projesinin 7/24 otonom takip sistemi.

Klasör yapısı:
- main.py: Ana tarama ve Telegram bildirim mantığı
- veritabani.py: SQLite veritabanı işlemleri
- kaynaklar/toki_scraper.py: TOKİ resmî sitesinden duyuru taraması
- kaynaklar/resmi_gazete_scraper.py: Resmî Gazete'den TOKİ duyuruları
- app.py: Render web servisi + her 3 dakikada bir tarama döngüsü
- requirements.txt: Python bağımlılıkları
- .env: Gizli anahtarlar (Git'e yüklenmez)

Çalıştırma:
python main.py

Render kurulumu:
1. GitHub'a yükle
2. Render'da Web Service (Docker) oluştur
3. Port: 10000
4. Environment Variables: GEMINI_API_KEY (gerek yok ama isteğe bağlı), TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID
