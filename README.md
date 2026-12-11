# yt-beceri — YouTube içerik üreticileri için Türkçe Claude becerileri

YouTube kanalı yürütmenin tekrar eden işleri için 12 beceri: senaryo, kanca, başlık + küçük resim, kurgu notları, izleyici tutma, Shorts, SEO, bölümler, yorumlar, planlama, viral araştırma ve kanal denetimi.

- **Ücretsiz ve açık kaynak** (MIT lisansı)
- **Kayıt yok, API anahtarı yok, hesap bağlantısı yok.** Veriyi sen yapıştırırsın ya da YouTube Studio'dan dışa aktardığın dosyayı eklersin.
- **Hiçbir şeyi otomatik yayınlamaz.** Beceriler yalnızca metin, liste ve rapor üretir. Yükleme, yayınlama, yorum gönderme ya da kanal ayarı değiştirme yoktur; son karar ve tıklama her zaman senindir.
- **Python araçları yalnızca standart kütüphaneyi kullanır** (Python 3.8+). `pip install` gerekmez, internete bağlanmaz.

---

## Kurulum

### 1) Claude Code — eklenti olarak (önerilen)
Depoyu GitHub'a yükledikten sonra Claude Code oturumunda:

```
/plugin marketplace add KULLANICI_ADI/yt-beceri-paketi
/plugin install yt-beceri@yt-beceri-pazari
```

Ya da terminalden:

```bash
claude plugin marketplace add KULLANICI_ADI/yt-beceri-paketi
claude plugin install yt-beceri@yt-beceri-pazari
```

Yerel klasörden denemek için: `claude plugin marketplace add ./yt-beceri-paketi`.
Eklenti becerileri eklenti adıyla çağrılır: `/yt-beceri:yt-kanca`, `/yt-beceri:yt-senaryo` vb. Çoğu zaman çağırmana bile gerek yok; Claude isteğine uyan beceriyi kendisi seçer.

### 2) Claude Code — klasörleri kopyalayarak
```bash
# Tüm projelerde kullanmak için (kişisel)
cp -r skills/* ~/.claude/skills/

# Yalnızca bir projede kullanmak için
mkdir -p .claude/skills && cp -r skills/* .claude/skills/
```
Bu şekilde beceriler önek olmadan çağrılır: `/yt-kanca`, `/yt-bolumler`.

### 3) Claude uygulaması (web/masaüstü)
Kullanmak istediğin beceri klasörünü (ör. `skills/yt-kanca/`) zip'le ve Claude uygulamasının beceri yükleme ekranından yükle (kuruluşun beceri yüklemeye izin veriyorsa). Python araçları, kod çalıştırma özelliği açık olan oturumlarda çalışır.

Her beceri klasörü kendi kendine yeter: araçları ve gerekli yardımcı dosyaları kendi `scripts/` klasöründedir.

---

## Beceriler

| Beceri | Ne işe yarar | Python aracı |
|---|---|---|
| `yt-senaryo` | Konuşma diline uygun, görsel notlu senaryo yazar ya da mevcut senaryoyu sıkılaştırır | — |
| `yt-kanca` | İlk 5-20 saniye için kanca varyantları yazar ve puanlar | `kanca_puanla.py` |
| `yt-baslik-kucukresim` | Birbirini tamamlayan başlık + küçük resim eşleşmeleri ve brief'leri üretir, denetler | `baslik_kontrol.py` |
| `yt-kurgu-notlari` | Transkriptten zaman kodlu kurgu listesi çıkarır (kes, temizle, tekrar, B-roll, ekran) | `transkript_kurgu.py` |
| `yt-izleyici-tutma` | Tutma CSV'sini okur, düşüşleri ve o anda söyleneni bulur | `tutma_oku.py` |
| `yt-shorts` | Uzun videodan kesilecek ya da sıfırdan Shorts fikirleri ve senaryoları | — |
| `yt-seo` | Açıklama, etiket, hedef ifade yerleşimi ve kontrol listesi | — |
| `yt-bolumler` | Transkriptten bölüm taslağı çıkarır, YouTube kurallarına göre doğrular | `bolum_olustur.py` |
| `yt-yorumlar` | Yorumları temalara ayırır, yanıt taslakları ve video fikirleri çıkarır | — |
| `yt-planlama` | Kapasiteye uygun içerik takvimi ve puanlı fikir havuzu | — |
| `yt-viral-arastirma` | Nişteki outlier videoları kanal normaline göre bulur, kalıpları karşılaştırır | `viral_karsilastir.py` |
| `yt-kanal-denetimi` | Diğer becerileri birleştiren tam kanal denetimi ve 30 günlük eylem planı | (diğerlerini kullanır) |

### Nasıl kullanılır — örnek istekler

**yt-senaryo** — *"Q klavyeden F klavyeye geçiş deneyimim için 10 dakikalık bir senaryo yaz. Samimi bir ton istiyorum, elimde 30 günlük hız ölçümlerim var."*
Konu, süre, ton ve kanıtları sorar; kanca → bağlam → 3-5 blok → ortada yeniden kanca → tek eylem çağrısı yapısında, `[EKRAN: ...]` notlarıyla yazar. Kanıtı olmayan rakam yerine `[RAKAM GEREKLİ]` bırakır.

**yt-kanca** — *"Bu video için 5 farklı açılış yaz ve puanla."*
Farklı açılardan varyant yazar, `kanca_puanla.py` ile puanlar, zayıfları düzeltip yeniden puanlar ve en iyi ikisini verir.

**yt-baslik-kucukresim** — *"Hedef ifadem 'klavye hızı'. Bana 6 başlık + küçük resim eşleşmesi öner."*
Her eşleşme için başlık, en fazla 4 kelimelik küçük resim metni ve sahne brief'i üretir; tekrar eden, uzun ya da abartılı olanları araçla yakalar.

**yt-kurgu-notlari** — *"Ekteki SRT'den kurgucum için not çıkar, tempolu bir kanal olduğu için 12 saniyede bir görsel değişsin."*
`transkript_kurgu.py --gorsel 12` çalıştırır, çıktıyı transkripti okuyarak yapısal önerilerle zenginleştirir.

**yt-izleyici-tutma** — *"Tutma CSV'si ve transkript ekte, video 8:42. İzleyiciler nerede ve neden çıkıyor?"*
İlk 30 sn kaybını, en büyük düşüşleri ve o anda söyleneni gösterir; sonraki video için kontrol listesi verir.

**yt-shorts** — *"Bu uzun videodan 5 Shorts çıkar."*
Kendi başına anlamlı anları seçer, her biri için yeni ilk saniye, senaryo, ekran metni ve uzun videoya köprü önerir.

**yt-seo** — *"Bu videonun açıklamasını ve etiketlerini hazırla."* Arama önerilerini yapıştırırsan önceliği onlara göre verir.

**yt-bolumler** — *"Transkriptten bölümleri çıkar ve açıklamaya yapıştırılacak hale getir."*
Taslağı araçla çıkarır, sınırları ve başlıkları transkripti okuyarak düzeltir, `dogrula` geçene kadar düzenler.

**yt-yorumlar** — *"Son videonun yorumlarını yapıştırıyorum: öncelikli yanıt taslakları ve video fikirleri çıkar."* Yanıtlar taslaktır; hiçbiri gönderilmez.

**yt-planlama** — *"Haftada 8 saatim var, tek başımayım. Önümüzdeki 6 hafta için plan yap."*

**yt-viral-arastirma** — *"Ekteki CSV'de 5 rakip kanalın son 15'er videosu var. Ne tutuyor, ben ne yapmalıyım?"*

**yt-kanal-denetimi** — *"Kanalımı denetle. Son 30 videonun listesi, 2 videonun tutma verisi ve hedeflerim ekte."*

---

## Python araçları — hızlı başvuru

Her aracı kendi beceri klasöründen çalıştır. Tümü `--help` ile ayrıntılı kullanım gösterir; çoğu `--json` destekler.

```bash
# Kanca puanlama (varyantlar '---' satırıyla ayrılır)
python3 skills/yt-kanca/scripts/kanca_puanla.py --dosya ornekler/ornek_kancalar.txt

# Başlık + küçük resim denetimi
python3 skills/yt-baslik-kucukresim/scripts/baslik_kontrol.py --csv ornekler/ornek_baslik_adaylari.csv --anahtar "klavye"

# Transkriptten kurgu listesi (SRT, VTT ya da '00:12 metin' satırlı TXT)
python3 skills/yt-kurgu-notlari/scripts/transkript_kurgu.py ornekler/ornek_video.srt --csv kurgu.csv

# İzleyici tutma CSV'si
python3 skills/yt-izleyici-tutma/scripts/tutma_oku.py ornekler/ornek_tutma.csv --sure 2:12 --transkript ornekler/ornek_video.srt

# Bölümler: öner ve doğrula
python3 skills/yt-bolumler/scripts/bolum_olustur.py oner ornekler/ornek_video.srt
python3 skills/yt-bolumler/scripts/bolum_olustur.py dogrula ornekler/ornek_bolumler.txt --sure 2:12

# Viral karşılaştırma
python3 skills/yt-viral-arastirma/scripts/viral_karsilastir.py ornekler/ornek_videolar.csv --bugun 2026-12-11
```

### Veri biçimleri
- **Transkript:** `.srt`, `.vtt` ya da her satırı zaman damgasıyla başlayan `.txt` (`00:12 metin`, `[01:02:03] metin`). YouTube'un otomatik VTT'sindeki kayan tekrarlar temizlenir.
- **İzleyici tutma CSV'si:** YouTube Studio'da videonun analiz ekranından elle dışa aktarılır. Sütun adları dile/sürüme göre değişebildiği için araç konum ve tutma sütunlarını kendisi bulmaya çalışır; bulamazsa mevcut sütunları listeler, `--konum-sutunu` ve `--tutma-sutunu` ile belirtirsin. Konum saniye, `dd:ss`, oran ya da yüzde; tutma oran ya da yüzde olabilir. Virgül/noktalı virgül/sekme ayraçları desteklenir.
- **Viral CSV'si:** en az `baslik, goruntulenme`; daha iyisi `kanal, tarih, sure, abone` de. Türkçe ya da İngilizce sütun adları ve "1,2 Mn", "45 B", "12.345" gibi sayı yazımları kabul edilir.
- **Başlık adayları CSV'si:** `baslik, kucukresim`.

### Puanlar hakkında
Kanca ve başlık puanları sezgisel kontrol listeleridir, başarı garantisi değildir. Gerçek ölçü yayın sonrası tıklanma oranı ve izleyici tutmadır. Eşik değerleri (ör. başlıkta 60 karakter, küçük resimde 4 kelime) kodda gerekçesiyle birlikte sabit olarak tanımlıdır; kanalına göre değiştirebilirsin.

---

## Güvenlik ve gizlilik ilkeleri
- Araçların hiçbiri ağ kütüphanesi kullanmaz; testler bunu denetler.
- Becerilerin hiçbiri YouTube'a ya da başka bir hesaba bağlanmaz, bir şey yüklemez, yayınlamaz, zamanlamaz, yorum göndermez ya da silmez.
- Yorum analizinde spam ve taciz yalnızca işaretlenir; otomatik moderasyon yoktur.

## Geliştirme
```bash
python3 tests/test_araclar.py        # araç ve beceri yapısı testleri
claude plugin validate .             # Claude Code eklenti doğrulaması (Claude Code kuruluysa)
```
Beceri yazım kuralları: `name` küçük harf, rakam ve tire (en fazla 64 karakter, "claude"/"anthropic" içeremez); `description` en fazla 1024 karakter, üçüncü şahıs, ne yaptığını ve ne zaman kullanılacağını söyler; `SKILL.md` gövdesi 500 satırın altında. Ayrıntı: Anthropic'in [beceri yazım rehberi](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices) ve Claude Code [eklenti pazarı belgeleri](https://code.claude.com/docs/en/plugin-marketplaces).

Katkılar memnuniyetle karşılanır: yeni sezgiler eklerken sabitleri gerekçesiyle yaz ve `tests/` altına bir test ekle.

## Lisans
MIT — bkz. [LICENSE](LICENSE).
