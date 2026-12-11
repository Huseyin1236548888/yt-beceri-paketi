---
name: yt-bolumler
description: Video transkriptinden YouTube bölümleri (chapters, zaman damgaları) taslağı çıkarır, açıklayıcı bölüm başlıkları yazar ve listeyi YouTube kurallarına göre (00:00 başlangıç, en az 3 bölüm, her biri en az 10 sn) yerel bir araçla doğrular. Kullanıcı bölüm, chapter, zaman damgası ya da açıklamaya timestamp eklemek istediğinde kullanılır.
---

# Bölümler (Chapters)

## İş akışı
1. **Taslak çıkar** (bu becerinin klasöründen):
   ```bash
   python3 scripts/bolum_olustur.py oner video.srt
   python3 scripts/bolum_olustur.py oner video.srt --adet 6 --min-sure 45
   ```
   Araç konu değişimlerini (kelime dağarcığı farkı, "şimdi/gelelim/son olarak" gibi geçişler, duraklamalar) sezgisel olarak bulur ve her bölümün anahtar kelimelerini ve ilk cümlesini gösterir. Başlıklar yalnızca yer tutucudur.
2. **Transkripti oku ve sınırları düzelt:** Bölüm, konunun gerçekten başladığı cümlede başlamalı. Gerekirse sınırı birkaç saniye kaydır, birleştir ya da böl.
3. **Başlıkları yaz:**
   - Kısa (ideal ≤ 35 karakter, en fazla ~50), izleyicinin arayacağı dilde
   - Sonucu ya da soruyu söyle: "İlk hafta: hız neden düştü" > "Bölüm 2"
   - İlk bölüm "Giriş" olabilir ama kanca güçlüyse daha açıklayıcı bir ad ver
4. **Doğrula:** son listeyi bir dosyaya yaz ve çalıştır:
   ```bash
   python3 scripts/bolum_olustur.py dogrula bolumler.txt --sure 12:30
   ```
   HATA varsa düzelt ve tekrar çalıştır; ancak geçerli olduğunda kullanıcıya ver.
5. Kullanıcıya açıklamaya yapıştırılacak bloğu ver:
```
00:00 Giriş
01:12 ...
```

## Kurallar
- Bölüm başlıkları videodaki içerikle birebir uyumlu olmalı; tıklatmak için yanıltıcı başlık yok.
- Bu beceri açıklamayı YouTube'a yazmaz; kullanıcı kendisi yapıştırır.
