---
name: yt-kanca
description: YouTube videosunun ilk 5-20 saniyesi için kanca (hook) varyantları yazar ve bunları yerel bir Python aracıyla 0-100 arası puanlar. Kullanıcı video girişi, açılış cümlesi, hook, ilk 30 saniye ya da izleyicinin başta kaçması konusunda yardım istediğinde kullanılır.
---

# Kanca (Hook)

İlk 30 saniye izleyici tutmanın en çok kaybedildiği yerdir. Kanca, izleyiciye "bu videoyu sonuna kadar izlersem ne kazanırım" sorusunu cevaplar.

## İş akışı
1. Videonun konusunu, vaadini ve varsa en çarpıcı anını (sonuç, sürpriz, rakam) öğren. Başlık ve küçük resim belliyse iste: kanca onların vaadini ilk cümlede doğrulamalı.
2. Farklı açılardan **en az 4 varyant** yaz:
   - **Sonuçla aç:** "30 günde hızımı iki katına çıkardım."
   - **Yaygın yanlışla aç:** "Herkes X yapıyor, ama asıl sorun Y."
   - **Soru/merak:** izleyicinin kafasındaki soruyu sor, cevabı ertele.
   - **Sahneyle aç:** en gerilimli anın ortasından başla.
3. Varyantları `---` satırıyla ayırıp bir dosyaya yaz ve puanla:
   ```bash
   python3 scripts/kanca_puanla.py --dosya kancalar.txt
   ```
   (Komutu bu becerinin klasöründen çalıştır. Tek metin için: `python3 scripts/kanca_puanla.py "metin"`. JSON için `--json`.)
4. Puanları ve önerileri oku, en zayıf iki varyantı düzelt ve yeniden puanla. Puan bir kontrol listesidir; ezber hüküm değildir. İki varyant yakınsa sesli okunduğunda daha doğal olanı öner.
5. Sonuçta en iyi 2 varyantı, her birinin yanında görsel notuyla (`[EKRAN: ...]`) ver.

## Aracın ölçtükleri
| Ölçüt | Puan | İyi örnek |
|---|---|---|
| Uzunluk (8-20 sn) | 15 | 20-45 kelime |
| Zayıf açılış yok | 20 | Selamlama, "bu videoda", abone çağrısı yok |
| Merak/vaat (ilk 2 cümle) | 20 | sonuç, hata, neden/nasıl, kişisel deneyim |
| Somutluk | 15 | sayı + birim ("30 günde", "₺4.000") |
| İzleyiciye hitap | 10 | "sen de ... yapıyorsan" |
| Gerilim/karşıtlık | 10 | "ama", "yerine", "değil" |
| Akıcılık | 10 | kısa cümle, dolgu kelime yok |

## Kurallar
- Başlıkta ve küçük resimde verilen vaadi kancada hemen doğrula; farklı bir şey vaat etme.
- Videoda karşılığı olmayan bir şeyi vaat etme. Abartılı kanca kısa vadede tıklatır, uzun vadede tutmayı düşürür.
- Bu beceri yalnızca metin üretir; hiçbir şeyi yayınlamaz.
