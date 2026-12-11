---
name: yt-kanal-denetimi
description: YouTube kanalının tam denetimini yapar - konumlandırma, paketleme (başlık ve küçük resim), izleyici tutma, içerik karışımı, yayın düzeni, SEO ve topluluk - ve kullanıcının paylaştığı verilere dayanarak öncelikli 30 günlük eylem planı çıkarır. Kullanıcı kanal denetimi, kanal analizi, "kanalım neden büyümüyor", kanal değerlendirmesi ya da genel strateji incelemesi istediğinde kullanılır.
---

# Kanal Denetimi

Bu beceri diğer becerileri bir araya getirir. Hesaba bağlanmaz: tüm veriler kullanıcının yapıştırdığı ya da dışa aktardığı dosyalardır.

## Veri iste (ne varsa; eksik olan bölüm atlanır ve raporda "veri yok" yazılır)
1. Kanal tanımı: konu, hedef izleyici, kanal açıklaması, abone sayısı, kanal yaşı
2. Son 20-30 videonun listesi: başlık, görüntülenme, yayın tarihi, süre; varsa TO (tıklanma oranı) ve ortalama izlenme süresi (Studio'dan CSV)
3. 2-3 videonun izleyici tutma CSV'si ve transkripti (en iyi ve en kötü performans gösterenler)
4. Son videolardan bir yorum örneği
5. Kanalın hedefi ve haftalık üretim kapasitesi

## Denetim adımları
Bu kontrol listesini yanıtına kopyala ve ilerledikçe işaretle:
```
- [ ] 1. Konumlandırma
- [ ] 2. Paketleme
- [ ] 3. Tutma
- [ ] 4. İçerik karışımı ve düzen
- [ ] 5. Aranabilirlik
- [ ] 6. Topluluk
- [ ] 7. Eylem planı
```
1. **Konumlandırma:** Kanal tek cümlede kime ne vaat ediyor? Son 10 video bu vaadi tutuyor mu?
2. **Paketleme:** Video listesini kanalın kendi medyanına göre değerlendir; bunun için listeyi `yt-viral-arastirma` aracına ver (tek kanal da olur; en iyi/en kötü videoları ayırır). En iyi ve en kötü 5 videonun başlıklarını `yt-baslik-kucukresim` aracıyla denetle.
3. **Tutma:** Verilen CSV'leri `yt-izleyici-tutma` aracıyla oku. Videolar arası ortak düşüş kalıplarını ara (uzun giriş, sponsor yeri, orta bölüm sarkması).
4. **İçerik karışımı ve düzen:** Seri/tekil, uzun/Shorts oranı, yayın aralığının düzeni, kapasiteyle uyumu.
5. **Aranabilirlik:** Başlık ve açıklamaların hedef ifadeleri içerip içermediği, bölüm kullanımı (`yt-seo`, `yt-bolumler`).
6. **Topluluk:** Yorumlara yanıt düzeni, tekrar eden sorular (`yt-yorumlar`).
7. **Eylem planı:** Bulguları etki/emek oranına göre sırala.

## Rapor biçimi
```
# Kanal denetimi — [kanal]  (veri tarihi: ...)
## Özet: en önemli 3 bulgu
## Puan kartı (1-5, her biri bir cümle gerekçeyle; veri yoksa "—")
| Alan | Puan | Gerekçe |
## Ayrıntılı bulgular (alan başına: kanıt → çıkarım → öneri)
## 30 günlük eylem planı
| Hafta | Yapılacak | Beklenen etki | Nasıl ölçülecek |
## Bilinmeyenler: hangi veri gelirse hangi sonuç netleşir
```

## Kurallar
- Her bulgu kullanıcının verdiği bir veriye dayanmalı; veri yoksa öneri genel tavsiye olarak işaretlenir.
- Algoritma hakkında kanıtsız kesin iddiada bulunma.
- Bu beceri kanalda hiçbir ayarı değiştirmez, hiçbir videoyu düzenlemez ya da yayınlamaz.
