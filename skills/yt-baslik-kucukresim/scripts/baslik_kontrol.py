#!/usr/bin/env python3
"""Başlık + küçük resim (thumbnail) metni eşleşme denetleyicisi.

Yalnızca Python standart kütüphanesi kullanır. İnternete bağlanmaz.

Kullanım:
    python3 baslik_kontrol.py --baslik "30 Günde Türkçe Klavye Hızımı 2 Katına Çıkardım" \
        --kucukresim "45 → 92 KS" --anahtar "klavye hızı"
    python3 baslik_kontrol.py --csv adaylar.csv --anahtar "klavye hızı"
        # CSV sütunları: baslik, kucukresim (isteğe bağlı: not)
    python3 baslik_kontrol.py --csv adaylar.csv --json

Kurallar sezgiseldir: başlık ve küçük resim birbirini TEKRARLAMAMALI, TAMAMLAMALI.
"""
import argparse
import csv
import json
import re
import sys
import unicodedata

# Mobil arama/öneri listelerinde başlıklar genellikle 50-70 karakter civarında kesilir.
# 60 karakter, çoğu yüzeyde tamamen görünen güvenli sınırdır.
BASLIK_IDEAL_MAKS = 60
BASLIK_UYARI_MAKS = 70
BASLIK_SERT_MAKS = 100  # YouTube'un başlık alanı sınırı
# Anahtar kelime ilk 40 karakterde olursa kesilse bile görünür kalır.
ANAHTAR_ON_KISIM = 40
# Küçük resim metni telefonda bir bakışta okunmalı: en fazla 4-5 kelime.
KUCUKRESIM_MAKS_KELIME = 4
# Başlık ile küçük resim arasında kelimelerin yarısından fazlası ortaksa tekrar sayılır.
TEKRAR_ESIGI = 0.5

ABARTI = [
    "şok", "şoke", "inanamayacaksınız", "inanılmaz", "çıldırdım", "efsane",
    "kesinlikle izle", "mutlaka izle", "son dakika", "olay", "bomba",
    "you won't believe", "shocking", "gone wrong", "insane",
]
DOLGU = {"ve", "ile", "bir", "bu", "şu", "için", "da", "de", "ki", "mi", "the", "a", "an", "and", "to", "of"}


def tr_kucuk(m):
    return m.replace("I", "ı").replace("İ", "i").lower()


def kelimeler(m):
    return re.findall(r"[\wçğıöşüâîû']+", tr_kucuk(m))


def emoji_sayisi(m):
    return sum(1 for ch in m if unicodedata.category(ch) == "So")


def buyuk_harf_orani(m):
    harfler = [c for c in m if c.isalpha()]
    if not harfler:
        return 0.0
    return sum(1 for c in harfler if c.isupper()) / len(harfler)


def denetle(baslik, kucukresim="", anahtar=None):
    sorunlar, iyi = [], []
    puan = 100
    n = len(baslik)

    if n == 0:
        return {"puan": 0, "sorunlar": ["Başlık boş."], "iyi": []}
    if n > BASLIK_SERT_MAKS:
        puan -= 40
        sorunlar.append(f"Başlık {n} karakter; YouTube {BASLIK_SERT_MAKS} karakterden uzununu kabul etmez.")
    elif n > BASLIK_UYARI_MAKS:
        puan -= 15
        sorunlar.append(f"Başlık {n} karakter; mobilde kesilir. {BASLIK_IDEAL_MAKS} altına indir.")
    elif n > BASLIK_IDEAL_MAKS:
        puan -= 5
        sorunlar.append(f"Başlık {n} karakter; bazı yüzeylerde sonu kesilebilir.")
    elif n < 20:
        puan -= 5
        sorunlar.append("Başlık çok kısa; konu ve vaat net mi?")
    else:
        iyi.append(f"Uzunluk iyi ({n} karakter).")

    bo = buyuk_harf_orani(baslik)
    if bo > 0.6 and n > 15:
        puan -= 10
        sorunlar.append("Başlığın çoğu BÜYÜK HARF; okunabilirliği düşürür. Tek bir kelimeyi vurgula.")

    if re.search(r"[!?]{2,}", baslik):
        puan -= 5
        sorunlar.append("Art arda ünlem/soru işareti var; tek işaret yeterli.")
    e = emoji_sayisi(baslik)
    if e > 1:
        puan -= 5
        sorunlar.append(f"Başlıkta {e} emoji var; en fazla bir tane kullan.")

    kucuk = tr_kucuk(baslik + " " + kucukresim)
    abarti = [a for a in ABARTI if a in kucuk]
    if abarti:
        puan -= 10
        sorunlar.append("Abartılı ifadeler (" + ", ".join(abarti) +
                        "). Video bunu karşılamıyorsa izleyici ilk 30 sn'de çıkar; somut vaat daha güvenli.")

    if re.search(r"\d", baslik):
        iyi.append("Başlıkta somut bir sayı var.")

    if anahtar:
        a = tr_kucuk(anahtar)
        konum = tr_kucuk(baslik).find(a)
        if konum == -1:
            puan -= 10
            sorunlar.append(f"Anahtar ifade (\"{anahtar}\") başlıkta geçmiyor.")
        elif konum > ANAHTAR_ON_KISIM:
            puan -= 5
            sorunlar.append(f"Anahtar ifade {konum}. karakterde; öne al.")
        else:
            iyi.append("Anahtar ifade başlığın önünde.")

    detay_kr = {}
    if kucukresim:
        kk = kelimeler(kucukresim)
        detay_kr["kelime"] = len(kk)
        if len(kk) > KUCUKRESIM_MAKS_KELIME:
            puan -= 10
            sorunlar.append(f"Küçük resim metni {len(kk)} kelime; telefonda okunmaz. "
                            f"En fazla {KUCUKRESIM_MAKS_KELIME} kelime.")
        else:
            iyi.append("Küçük resim metni kısa.")
        bk = {k for k in kelimeler(baslik) if k not in DOLGU}
        kks = {k for k in kk if k not in DOLGU}
        if kks:
            ortak = bk & kks
            oran = len(ortak) / len(kks)
            detay_kr["tekrar_orani"] = round(oran, 2)
            if oran > TEKRAR_ESIGI:
                puan -= 15
                sorunlar.append("Küçük resim metni başlığı tekrar ediyor (" + ", ".join(sorted(ortak)) +
                                "). Küçük resim duyguyu/sonucu, başlık bağlamı versin.")
            else:
                iyi.append("Başlık ve küçük resim birbirini tamamlıyor.")
    else:
        detay_kr["not"] = "Küçük resim metni verilmedi (metinsiz küçük resim de geçerli bir seçim)."

    return {"puan": max(0, puan), "karakter": n, "kucukresim": detay_kr, "sorunlar": sorunlar, "iyi": iyi}


def csv_oku(yol):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        ornek = f.read(4096)
        f.seek(0)
        try:
            lehce = csv.Sniffer().sniff(ornek, delimiters=",;\t")
        except csv.Error:
            lehce = csv.excel
        okuyucu = csv.DictReader(f, dialect=lehce)
        satirlar = []
        for r in okuyucu:
            r = {tr_kucuk((k or "").strip()): (v or "").strip() for k, v in r.items()}
            baslik = r.get("baslik") or r.get("başlık") or r.get("title") or ""
            kr = r.get("kucukresim") or r.get("küçükresim") or r.get("küçük resim") or r.get("thumbnail") or ""
            if baslik:
                satirlar.append((baslik, kr))
        return satirlar


def main():
    ap = argparse.ArgumentParser(description="Başlık + küçük resim metni denetleyicisi.")
    ap.add_argument("--baslik")
    ap.add_argument("--kucukresim", default="", help="Küçük resimdeki metin (yoksa boş bırak)")
    ap.add_argument("--csv", help="baslik,kucukresim sütunlu CSV")
    ap.add_argument("--anahtar", help="Aranma için hedef anahtar ifade")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    if a.csv:
        try:
            ciftler = csv_oku(a.csv)
        except OSError as e:
            sys.exit(f"CSV okunamadı: {e}")
        if not ciftler:
            sys.exit("CSV'de 'baslik' sütunu bulunamadı ya da satır yok.")
    elif a.baslik:
        ciftler = [(a.baslik, a.kucukresim)]
    else:
        ap.print_help()
        sys.exit(1)

    sonuclar = []
    for i, (b, k) in enumerate(ciftler, 1):
        s = denetle(b, k, a.anahtar)
        s.update({"sira": i, "baslik": b, "kucukresim_metni": k})
        sonuclar.append(s)

    if a.json:
        print(json.dumps(sonuclar, ensure_ascii=False, indent=2))
        return
    for s in sorted(sonuclar, key=lambda x: -x["puan"]):
        print(f"\n=== #{s['sira']} — {s['puan']}/100 ===")
        print(f"Başlık      : {s['baslik']}")
        print(f"Küçük resim : {s['kucukresim_metni'] or '(metin yok)'}")
        for x in s["iyi"]:
            print("  + " + x)
        for x in s["sorunlar"]:
            print("  - " + x)
    print("\nNot: Bu bir lint aracıdır. Son seçimi A/B testi ya da gerçek TO (tıklanma oranı) belirler.")


if __name__ == "__main__":
    main()
