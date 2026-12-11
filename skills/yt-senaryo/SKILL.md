---
name: yt-senaryo
description: YouTube videosu için konuşma diline uygun, izleyiciyi sonuna kadar tutan senaryo yazar ya da mevcut senaryoyu sıkılaştırır. Kullanıcı video senaryosu, metin, konuşma akışı, giriş-gelişme-sonuç yapısı ya da "videoda ne anlatayım" istediğinde kullanılır (YouTube script).
---

# YouTube Senaryosu

Amaç: okunduğunda doğal duyulan, her bölümü bir sonrakine bağlayan ve vaadini erken veren bir senaryo.

## Önce sor (yalnızca eksikse, tek mesajda)
- Konu ve izleyicinin videodan alacağı TEK somut sonuç
- Hedef süre (dakika) ve format (anlatım, eğitim, vlog, inceleme, deneme)
- Kanalın ses tonu: samimi/esprili/ciddi. Örnek eski bir senaryo varsa iste.
- Elinde olan kanıtlar: sayılar, ekran kayıtları, deney sonuçları

## Yapı
1. **Kanca (0-20 sn):** Sonucu ya da en çarpıcı anı göster, vaadi söyle. Selamlama ve kanal tanıtımı yok. Kanca için `yt-kanca` becerisini kullan.
2. **Bağlam (20-60 sn):** Neden önemli, izleyici neden sana güvenmeli. Kısa tut.
3. **Ana gövde:** 3-5 blok. Her blok: iddia → kanıt/gösterim → izleyiciye anlamı. Her bloğun sonunda bir sonrakine merak köprüsü kur ("ama asıl sorun ikinci haftada çıktı").
4. **Yeniden kanca (ortalarda):** Videonun yarısında yeni bir soru ya da gerilim aç; tutmanın tipik olarak düştüğü yer burasıdır.
5. **Kapanış:** Vaadi yerine getir, tek cümlelik özet, ardından TEK eylem çağrısı (ilgili video, yorum sorusu ya da abonelik). Bitiş ekranından önce uzun veda yok.

## Yazım kuralları
- Kulak için yaz: kısa cümleler (en fazla ~15 kelime), konuşma Türkçesi, "siz" yerine kanalın kullandığı hitap.
- Her paragrafın yanına köşeli parantezle görsel not ekle: `[EKRAN: grafik]`, `[B-ROLL: klavye yakın çekim]`, `[METİN: 45 → 92]`.
- Süre tahmini: Türkçe konuşma ~130-150 kelime/dakika. Senaryonun sonunda toplam kelime ve tahmini süreyi yaz.
- Kanıtı olmayan iddia, uydurma istatistik ya da uydurma alıntı yazma. Eksik bilgi için `[RAKAM GEREKLİ]` yer tutucusu bırak.

## Çıktı biçimi
```
# [Çalışma başlığı]
Hedef: [izleyicinin alacağı sonuç] · Tahmini süre: [dk] · Kelime: [n]

## Kanca
[metin]  [görsel notu]

## Bölüm 1 — [ad]
...
## Kapanış
...
---
Açık sorular: [senaryoyu güçlendirecek eksik bilgiler]
```

## Mevcut senaryoyu düzenlerken
Önce en büyük üç sorunu söyle (ör. vaat geç geliyor, orta kısım tekrar ediyor), sonra düzeltilmiş metni ver. Kullanıcının kendi espri ve ifadelerini koru.

## Sınır
Bu beceri yalnızca metin üretir. Hiçbir şeyi yüklemez, yayınlamaz ya da kanal ayarlarını değiştirmez.
