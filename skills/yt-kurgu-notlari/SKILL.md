---
name: yt-kurgu-notlari
description: Bir video transkriptinden (SRT, VTT ya da zaman damgalı metin) kurgucu için zaman kodlu kurgu listesi çıkarır - kesilecek sessizlikler, dolgu kelimeler, tekrar çekimler, B-roll ve ekran grafiği gereken yerler. Kullanıcı kurgu notu, edit listesi, montaj talimatı, "nereleri keseyim" ya da kurgucuya brief istediğinde kullanılır.
---

# Transkriptten Kurgu Notları

## Girdi
- Transkript dosyası: `.srt`, `.vtt` ya da her satırı `00:12 metin` biçiminde `.txt`.
- Transkript yoksa: kullanıcı kurgu programının ya da YouTube Studio'nun altyazı dışa aktarımını kullanabilir. Bu beceri internetten bir şey indirmez.

## İş akışı
1. Aracı çalıştır (bu becerinin klasöründen):
   ```bash
   python3 scripts/transkript_kurgu.py video.srt
   python3 scripts/transkript_kurgu.py video.srt --bosluk 1.2 --gorsel 15 --csv kurgu.csv
   ```
   - `--bosluk`: bu kadar saniyeden uzun sessizlikler işaretlenir (varsayılan 1.5).
   - `--gorsel`: bu kadar saniye görsel değişiklik yoksa B-roll önerilir (varsayılan 20; hızlı tempolu kanallar için 8-12).
   - `--csv`: kurgu programına işaretçi olarak aktarılabilecek liste.
2. Araç çıktısındaki tür etiketleri:
   - **KES**: sessizlik ya da yalnızca dolgu ses
   - **TEMİZLE**: cümle kalsın, içindeki dolgu kelimeler kesilsin
   - **TEKRAR**: aynı cümle yeniden söylenmiş; genelde son deneme tutulur
   - **EKRAN**: konuşmacı bir şey gösteriyor ("ekranda", "bakın", "linki")
   - **METİN**: sayı geçiyor; ekranda yazı/grafik düşün
   - **B-ROLL**: uzun süre aynı görüntü
3. Araç çıktısını kör kopyalama. Transkripti oku ve listeyi şu açılardan zenginleştir:
   - Anlatının konudan saptığı, kısaltılabilecek bölümler (araç bunu bilemez)
   - Kancanın vaadini geç karşılayan yerler: daha öne taşınabilecek sahne var mı?
   - Espri/duygu anları: kesilmemesi gereken nefes payları
4. Kurgucuya verilecek son notu şu biçimde hazırla:

```
# Kurgu notları — [video]
Hedef süre: [dk] · Tahmini kazanç: ~[sn] (sessizlik/dolgu/tekrar)

## Öncelikli kesimler
| Zaman | Yap | Neden |
## Görsel ihtiyaçlar
| Zaman | Ne göster | Kaynak (ekran kaydı/B-roll/grafik) |
## Yapısal öneriler
- ...
```

## Sınır
Araç videoya dokunmaz, yalnızca not üretir. Her kesim kurgu programında dinlenerek onaylanmalı. Hiçbir şey yüklenmez ya da yayınlanmaz.
