---
name: yt-baslik-kucukresim
description: YouTube başlığı ile küçük resim (thumbnail) metnini birlikte tasarlar, birbirini tekrar etmeyen eşleşmeler önerir ve yerel bir lint aracıyla uzunluk, büyük harf, abartı, anahtar ifade ve tekrar sorunlarını denetler. Kullanıcı başlık, thumbnail, küçük resim fikri, tıklanma oranı (TO/CTR) ya da A/B testi adayları istediğinde kullanılır.
---

# Başlık + Küçük Resim Eşleştirme

Başlık ve küçük resim tek bir vaadin iki yarısıdır. Küçük resim duyguyu ya da sonucu gösterir; başlık bağlamı ve aranabilirliği verir. Aynı kelimeleri tekrar etmeleri boşa harcanmış alandır.

## İş akışı
1. Öğren: videonun vaadi, hedef izleyici, (varsa) aranma için hedef anahtar ifade, videoda gösterilebilecek en güçlü görsel an.
2. **5-8 eşleşme** üret. Her biri için:
   - Başlık (ideal ≤60 karakter, anahtar ifade öne yakın)
   - Küçük resim metni (en fazla 4 kelime ya da hiç metin yok)
   - Küçük resim sahnesi: ana nesne/yüz, ifade, arka plan, kontrast, tek odak noktası
   - Hangi merakı oynadığı (sonuç, karşılaştırma, hata, dönüşüm, gizem)
3. Adayları `baslik,kucukresim` sütunlu bir CSV'ye yaz ve denetle:
   ```bash
   python3 scripts/baslik_kontrol.py --csv adaylar.csv --anahtar "hedef ifade"
   ```
   Tek çift için: `--baslik "..." --kucukresim "..."`. JSON için `--json`.
4. Sorun çıkanları düzelt, yeniden denetle. Kullanıcıya en iyi 3 eşleşmeyi, her birinin neden çalışabileceğiyle birlikte sun. YouTube Studio'nun yerleşik test özelliği varsa A/B testi için iki farklı açıdan aday seçmesini öner.

## Küçük resim brief'i şablonu
```
Eşleşme #N
Başlık: ...
Küçük resim metni: ... (veya "metinsiz")
Sahne: [ana konu], [yüz ifadesi/eylem], [arka plan], [renk kontrastı]
Telefonda okunur mu: 3 saniyede anlaşılıyor mu? evet/hayır
Vaat videoda nerede karşılanıyor: [zaman]
```

## Kurallar
- Videonun karşılamadığı vaat yok. Tıklanıp hemen terk edilen video, hiç tıklanmayandan daha çok zarar görür.
- Başka kanalların küçük resimlerini birebir kopyalama; kalıbı al, kendi sahneni kur.
- Bu beceri görsel üretmez ve hiçbir şeyi YouTube'a yüklemez; yalnızca metin ve brief verir.
