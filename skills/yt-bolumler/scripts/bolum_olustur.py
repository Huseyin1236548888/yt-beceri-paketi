#!/usr/bin/env python3
"""YouTube bölümleri (chapters): transkriptten taslak önerir ve bölüm listesini doğrular.

Yalnızca Python standart kütüphanesi kullanır. Hiçbir şeyi YouTube'a göndermez;
çıktıyı açıklamaya sen yapıştırırsın.

Kullanım:
    python3 bolum_olustur.py oner video.srt                 # taslak bölümler
    python3 bolum_olustur.py oner video.srt --adet 6 --min-sure 45
    python3 bolum_olustur.py dogrula bolumler.txt --sure 12:30

Doğrulanan YouTube kuralları: ilk bölüm 00:00'da başlar, en az 3 bölüm vardır,
her bölüm en az 10 saniyedir ve zamanlar artan sıradadır.
"""
import argparse
import math
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transkript import transkript_oku, zaman_yaz, zaman_ayristir, kelimeler, tr_kucuk  # noqa: E402

MIN_BOLUM = 3          # YouTube'un otomatik bölüm göstermesi için en az bölüm sayısı
MIN_BOLUM_SN = 10      # YouTube'un kabul ettiği en kısa bölüm
# Karşılaştırma penceresi: sınırın iki yanındaki 60 sn'lik konuşma.
PENCERE_SN = 60
GECIS = [
    "şimdi", "gelelim", "geçelim", "sıradaki", "sırada", "ikinci", "üçüncü", "dördüncü",
    "son olarak", "peki", "öncelikle", "ilk olarak", "bir sonraki", "diğer", "öte yandan",
    "toparlarsak", "özetle", "next", "now let's", "moving on", "finally", "first",
]
DURAK = set("""
ve veya ile ama fakat de da ki mi mı mu mü bu şu o bir iki için gibi kadar daha çok
en ben sen biz siz onlar bunu şunu onu bana sana ona bize size var yok olarak olan
ise ya hem çünkü eğer sonra önce şey yani işte aslında zaten hani artık hiç her
nasıl neden ne kim burada şurada orada böyle şöyle öyle diye değil evet hayır tamam
bunlar şunlar onlar bizim sizin onların kendi yine bile sadece ayrıca şimdi peki
the a an and or but to of in on for is are was it this that with you we i
""".split())


def icerik_kelimeleri(metin):
    return [k for k in kelimeler(metin) if k not in DURAK and len(k) > 2 and not k.isdigit()]


def tr_baslik(m):
    """Türkçe'ye uygun ilk harf büyütme (i -> İ, ı -> I)."""
    if not m:
        return m
    ilk = {"i": "İ", "ı": "I"}.get(m[0], m[0].upper())
    return ilk + m[1:]


def kosinus(a, b):
    if not a or not b:
        return 0.0
    ortak = set(a) & set(b)
    pay = sum(a[k] * b[k] for k in ortak)
    payda = math.sqrt(sum(v * v for v in a.values())) * math.sqrt(sum(v * v for v in b.values()))
    return pay / payda if payda else 0.0


def pencere_kelime(segler, a, b):
    c = Counter()
    for s in segler:
        if s["bas"] >= a and s["bas"] < b:
            c.update(icerik_kelimeleri(s["metin"]))
    return c


def oner(segler, adet, min_sure):
    toplam = segler[-1]["son"]
    if adet is None:
        # Yaklaşık her 2-3 dakikada bir bölüm; en az 3, en fazla 12.
        adet = max(MIN_BOLUM, min(12, round(toplam / 150) + 1))
    adaylar = []
    for i in range(1, len(segler)):
        t = segler[i]["bas"]
        if t < min_sure or toplam - t < min_sure:
            continue
        once = pencere_kelime(segler, t - PENCERE_SN, t)
        sonra = pencere_kelime(segler, t, t + PENCERE_SN)
        farklilik = 1 - kosinus(once, sonra)
        bosluk = segler[i]["bas"] - segler[i - 1]["son"]
        ilk = tr_kucuk(segler[i]["metin"])[:40]
        gecis = any(ilk.startswith(g) or (" " + g + " ") in (" " + ilk) for g in GECIS)
        skor = farklilik + (0.25 if gecis else 0) + min(0.2, max(0.0, bosluk) * 0.1)
        adaylar.append((skor, t, gecis))
    adaylar.sort(reverse=True)
    secilen = [0.0]
    for skor, t, _ in adaylar:
        if len(secilen) >= adet:
            break
        if all(abs(t - s) >= min_sure for s in secilen):
            secilen.append(t)
    secilen.sort()

    bolumler = []
    for i, t in enumerate(secilen):
        bitis = secilen[i + 1] if i + 1 < len(secilen) else toplam
        c = pencere_kelime(segler, t, bitis)
        anahtar = [k for k, _ in c.most_common(4)]
        ilk_cumle = next((s["metin"] for s in segler if s["bas"] >= t), "")
        bolumler.append({"bas": t, "bit": bitis, "anahtar": anahtar,
                         "ilk_cumle": ilk_cumle[:90]})
    return bolumler


def dogrula(satirlar, sure=None):
    rx = re.compile(r"^\s*(\d{1,2}:\d{2}(?::\d{2})?)\s*[-–—:]?\s*(.+)$")
    bolumler, hatalar, uyarilar = [], [], []
    for satir in satirlar:
        m = rx.match(satir)
        if m:
            bolumler.append((zaman_ayristir(m.group(1)), m.group(1), m.group(2).strip()))
    if not bolumler:
        return [], ["Zaman damgalı bölüm satırı bulunamadı (ör. '00:00 Giriş')."], []
    if bolumler[0][0] != 0:
        hatalar.append(f"İlk bölüm 00:00 olmalı; şu an {bolumler[0][1]}.")
    if len(bolumler) < MIN_BOLUM:
        hatalar.append(f"En az {MIN_BOLUM} bölüm gerekli; {len(bolumler)} var.")
    for i in range(1, len(bolumler)):
        fark = bolumler[i][0] - bolumler[i - 1][0]
        if fark <= 0:
            hatalar.append(f"{bolumler[i][1]} bir öncekinden sonra değil.")
        elif fark < MIN_BOLUM_SN:
            hatalar.append(f"'{bolumler[i - 1][2]}' bölümü {fark:.0f} sn; en az {MIN_BOLUM_SN} sn olmalı.")
    if sure:
        if bolumler[-1][0] >= sure - MIN_BOLUM_SN:
            hatalar.append("Son bölüm videonun bitişine 10 sn'den yakın ya da süreyi aşıyor.")
    for _, z, ad in bolumler:
        if len(ad) > 50:
            uyarilar.append(f"{z} başlığı {len(ad)} karakter; ilerleme çubuğunda kesilir, kısalt.")
        if ad.lower() in {"bölüm 1", "bölüm 2", "kısım 1", "part 1"}:
            uyarilar.append(f"{z} başlığı açıklayıcı değil ('{ad}').")
    return bolumler, hatalar, uyarilar


def main():
    ap = argparse.ArgumentParser(description="YouTube bölümleri: öner ve doğrula.")
    alt = ap.add_subparsers(dest="komut", required=True)
    o = alt.add_parser("oner", help="Transkriptten taslak bölüm öner")
    o.add_argument("transkript")
    o.add_argument("--adet", type=int, help="Hedef bölüm sayısı (varsayılan: süreye göre)")
    o.add_argument("--min-sure", type=float, default=45, help="Bölümler arası en az saniye (varsayılan 45)")
    d = alt.add_parser("dogrula", help="Bölüm listesini YouTube kurallarına göre denetle")
    d.add_argument("dosya", help="'00:00 Başlık' satırları içeren metin dosyası ('-' = stdin)")
    d.add_argument("--sure", help="Video süresi (saniye ya da dd:ss)")
    a = ap.parse_args()

    if a.komut == "oner":
        try:
            segler = transkript_oku(a.transkript)
        except (OSError, ValueError) as e:
            sys.exit(f"Transkript okunamadı: {e}")
        bolumler = oner(segler, a.adet, max(MIN_BOLUM_SN, a.min_sure))
        print("# Taslak bölümler (başlıkları sen/Claude yeniden yazmalı)\n")
        for b in bolumler:
            print(f"{zaman_yaz(b['bas'])} [{', '.join(b['anahtar']) or 'giriş'}]")
            print(f"    başlangıç: “{b['ilk_cumle']}”")
        print("\n# Açıklamaya yapıştırılacak biçim (yer tutucu başlıklar)\n")
        for i, b in enumerate(bolumler):
            ad = "Giriş" if i == 0 else tr_baslik(" ".join(b["anahtar"][:3])) or f"Bölüm {i + 1}"
            print(f"{zaman_yaz(b['bas'])} {ad}")
        return

    if a.dosya == "-":
        satirlar = sys.stdin.read().splitlines()
    else:
        try:
            with open(a.dosya, encoding="utf-8-sig") as f:
                satirlar = f.read().splitlines()
        except OSError as e:
            sys.exit(f"Dosya okunamadı: {e}")
    bolumler, hatalar, uyarilar = dogrula(satirlar, zaman_ayristir(a.sure) if a.sure else None)
    print(f"{len(bolumler)} bölüm okundu.")
    for h in hatalar:
        print("HATA  : " + h)
    for u in uyarilar:
        print("UYARI : " + u)
    if not hatalar:
        print("Geçerli: YouTube bu listeyi bölüm olarak gösterebilir.")
    sys.exit(1 if hatalar else 0)


if __name__ == "__main__":
    main()
