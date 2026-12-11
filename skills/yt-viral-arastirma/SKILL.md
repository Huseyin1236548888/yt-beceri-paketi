---
name: yt-viral-arastirma
description: Bir nişteki videoların listesinden kanal ortalamasının çok üstünde performans gösterenleri (outlier) yerel bir Python aracıyla bulur, başlık/süre/format kalıplarını karşılaştırır ve kullanıcının kanalına uyarlanabilir fikirler çıkarır. Kullanıcı viral video araştırması, rakip analizi, niş araştırması, "bu konuda ne tutuyor" ya da outlier video bulma istediğinde kullanılır.
---

# Viral Araştırma

Ham görüntülenme yanıltıcıdır: 2 milyon aboneli kanalda 500 bin izlenme sıradandır, 10 bin aboneli kanalda olağanüstüdür. Bu beceri her videoyu **kendi kanalının normaline** göre ölçer.

## Veri toplama (API yok)
Kullanıcı 3-8 benzer kanalın son videolarını bir CSV'ye yazar (her kanaldan tercihen 10+ video). En az şu sütunlar: `baslik, goruntulenme`. Daha iyi sonuç için: `kanal, tarih, sure, abone`. Şablon: bu becerinin klasöründeki `ornek_videolar.csv`.

Görüntülenme "1,2 Mn", "45 B", "12.345" gibi yazılabilir; araç çevirir.

## İş akışı
1. Aracı çalıştır (bu becerinin klasöründen):
   ```bash
   python3 scripts/viral_karsilastir.py videolar.csv --bugun YYYY-AA-GG
   ```
   `--ilk 20` daha uzun liste, `--json` makine okunur çıktı verir.
2. Araç her videoya bir **kat** değeri verir: görüntülenme / referans. Referans, kanalın listedeki medyanıdır (en az 3 video varsa); yoksa abone sayısı, o da yoksa liste medyanı. 3× ve üstü outlier sayılır.
3. Outlier'ları oku ve her biri için şu soruları cevapla:
   - Vaat neydi? (sonuç, hata, karşılaştırma, kişisel deney, gizem)
   - Konu mu yoksa paket (başlık + küçük resim) mi tuttu? Aynı konunun düşük performanslı versiyonu listede var mı?
   - Zamanlama etkisi var mı (haber, sezon, ürün çıkışı)?
4. Araçtaki ↑ işaretli kalıpları not et, ama küçük örneklemde tesadüf olabileceğini belirt.
5. Çıktı:

```
# Viral araştırma — [niş]
## Outlier'lar (kat, başlık, neden tuttuğuna dair hipotez)
## Tekrar eden kalıplar (kanıt gücüyle: güçlü/zayıf)
## Senin kanalına uyarlanmış 5 fikir
| Fikir | Hangi outlier'dan ilham | Senin farklı açın | Başlık + küçük resim taslağı |
```

## Kurallar
- Fikirleri kopyalama: kalıbı (yapı, vaat türü) al, konuyu ve açıyı kullanıcının deneyimine göre değiştir.
- Başkasının küçük resmini/başlığını birebir önermek yok.
- Bu beceri YouTube'dan veri çekmez, hiçbir hesaba bağlanmaz.
