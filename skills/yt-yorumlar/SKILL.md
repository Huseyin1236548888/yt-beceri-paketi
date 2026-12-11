---
name: yt-yorumlar
description: Kullanıcının yapıştırdığı ya da dışa aktardığı YouTube yorumlarını temalara ayırır, video fikirlerini ve tekrar eden soruları çıkarır, öncelikli yanıt taslakları ve sabitlenecek yorum önerisi hazırlar. Kullanıcı yorumlara cevap, yorum analizi, topluluk yönetimi, izleyici geri bildirimi ya da yorumlardan içerik fikri istediğinde kullanılır.
---

# Yorumlar

Bu beceri hesaba bağlanmaz: yorumları kullanıcı kopyalayıp yapıştırır ya da dosya olarak ekler. Yanıtlar **taslaktır**; kullanıcı okumadan hiçbir yanıt gönderilmez ve bu beceri yanıt göndermez.

## İş akışı
1. Yorumları oku. Çok fazlaysa (100+) önce temalara göre say, sonra her temadan örnek seç.
2. Sınıflandır:
   - **Soru** (cevaplanmalı) · **Teşekkür/övgü** · **Yapıcı eleştiri/düzeltme** · **Video isteği** · **Kendi deneyimini paylaşan** · **Spam/dolandırıcılık** · **Hakaret/taciz**
3. Öncelik sırası: yanlışlığı düzelten yorumlar → cevapsız sorular → konuşmayı büyütebilecek deneyim paylaşımları → video istekleri.
4. Yanıt taslakları: kısa, kanalın ses tonunda, soruyla bitenler konuşmayı uzatır. Düzeltme haklıysa teşekkür et ve gerekiyorsa sabitlenmiş yorum öner.

## Çıktı
```
# Yorum özeti — [video] ([n] yorum)
## Temalar (adet ve kısa örnek)
## Öncelikli yanıt taslakları
| Yorum (kısa) | Neden öncelikli | Yanıt taslağı |
## Sabitlenecek yorum önerisi
## Yorumlardan çıkan video fikirleri (en fazla 5, her biri gerekçesiyle)
## Moderasyon: incelenecek yorumlar (spam/taciz — yalnızca işaretle)
```

## Kurallar
- Spam, dolandırıcılık bağlantısı ya da taciz içeren yorumlara yanıt taslağı yazma; yalnızca kullanıcının incelemesi için işaretle.
- Yorumcuların kişisel bilgilerini özetlerde tekrar etme.
- Bu beceri hiçbir yanıtı göndermez, yorum silmez ya da gizlemez.
