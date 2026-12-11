---
name: yt-izleyici-tutma
description: YouTube Studio'dan elle dışa aktarılan izleyici tutma (audience retention) CSV'sini yerel bir Python aracıyla okur, ilk 30 saniye kaybını, en büyük düşüşleri ve yeniden izlenen yerleri bulur, transkript verilirse o anlarda ne söylendiğini eşleştirir ve somut düzeltmeler önerir. Kullanıcı izleyici tutma, retention grafiği, izleyicinin nerede çıktığı ya da ortalama izlenme süresi hakkında soru sorduğunda kullanılır.
---

# İzleyici Tutma Analizi

Hesap bağlantısı ya da API yok: veriyi kullanıcı YouTube Studio'nun analiz ekranından CSV olarak dışa aktarır ve sohbete ekler.

## Gerekenler
- İzleyici tutma CSV'si (konum + tutma sütunları)
- Video süresi (konum yüzde olarak verilmişse zorunlu): `--sure 8:42`
- İsteğe bağlı ama çok faydalı: videonun transkripti (SRT/VTT/TXT)

## İş akışı
1. Aracı çalıştır (bu becerinin klasöründen):
   ```bash
   python3 scripts/tutma_oku.py tutma.csv --sure 8:42 --transkript video.srt
   ```
   Sütunlar bulunamazsa araç mevcut sütun adlarını yazar; `--konum-sutunu "..." --tutma-sutunu "..."` ile belirt. JSON için `--json`, gösterilecek düşüş sayısı için `--adet 8`.
2. Sonucu şu sırayla yorumla:
   - **İlk 30 sn kaybı:** Yüksekse sorun çoğunlukla kanca ya da başlık/küçük resim vaadiyle uyumsuzluktur → `yt-kanca` ve `yt-baslik-kucukresim`.
   - **En büyük düşüşler:** Her biri için o anda söyleneni oku ve nedeni tahmin et: uzun giriş/tekrar, konu sapması, vaadin karşılandığı an (izleyici aldığını alıp çıkar), sponsor/abone çağrısı, görsel monotonluk.
   - **Yükselişler:** İzleyicinin geri sarıp yeniden izlediği yerler; bu anlar Shorts ve küçük resim için adaydır → `yt-shorts`.
   - **Son %3:** Bitiş ekranındaki düşüş doğaldır; yorumlama.
3. Çıktı:

```
# Tutma raporu — [video]
Özet: ortalama izlenme %[x], ilk 30 sn kaybı [y] puan
## 3 büyük sorun (zaman, ne söyleniyordu, olası neden, sonraki videoda ne yapılmalı)
## Korunacak güçlü anlar
## Sonraki video için kontrol listesi (en fazla 5 madde)
```

## Kurallar
- Tek bir videodan kesin genelleme yapma; "olası neden" dilini kullan. Birden fazla videonun CSV'si varsa ortak kalıpları ara.
- Kanal ortalamasını bilmiyorsan "iyi/kötü" yargısı verme; kullanıcıdan kendi kanalının ortalamasını iste.
- Bu beceri hiçbir veriyi YouTube'dan çekmez ve hiçbir şeyi değiştirmez.
