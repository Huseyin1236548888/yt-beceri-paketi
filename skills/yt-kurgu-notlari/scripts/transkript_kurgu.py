#!/usr/bin/env python3
"""Transkriptten kurgu listesi çıkarır: boşluklar, dolgu kelimeler, tekrar çekimler,
görsel/B-roll gereken yerler ve ekran/grafik ihtiyaçları.

Yalnızca Python standart kütüphanesi kullanır. Videoya dokunmaz; sadece not üretir.

Kullanım:
    python3 transkript_kurgu.py video.srt
    python3 transkript_kurgu.py video.vtt --bosluk 1.2 --gorsel 15
    python3 transkript_kurgu.py video.srt --csv kurgu.csv     # NLE'ye işaretçi olarak aktarmak için
    python3 transkript_kurgu.py video.srt --json
"""
import argparse
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transkript import transkript_oku, zaman_yaz, tr_kucuk, kelimeler  # noqa: E402

DOLGU = {
    "ıı", "ıııı", "ee", "eee", "eeee", "ımm", "hmm", "mmm", "şey", "yani", "işte",
    "falan", "filan", "hani", "açıkçası", "um", "uh", "uhm", "erm",
}
# 'aslında' ve 'yani' bazen anlam taşır; yalnızca yoğun kullanımda işaretlenir.
DOLGU_ESIGI = 2
EKRAN_IFADE = [
    "burada gördüğünüz", "gördüğünüz gibi", "ekranda", "şuraya", "şurada", "buraya bakın",
    "bakın", "bu grafik", "bu tablo", "şu kısım", "linki", "açıklamada", "as you can see",
    "look at", "on screen", "right here",
]
# Kısa parçanın içerik kelimelerinin %60'ı yakındaki parçada da varsa büyük olasılıkla
# aynı cümle yeniden çekilmiştir. 4 kelimeden kısa parçalar karşılaştırılmaz (yanlış alarm).
TEKRAR_BENZERLIK = 0.6
TEKRAR_MIN_KELIME = 4
DURAK = set("""ve veya ile ama de da ki mi mı bu şu o bir için gibi çok daha en ben sen biz siz
şimdi peki yani işte şey aslında hani the a an and to of""".split())


def icerik(kel):
    return {k for k in kel if k not in DURAK and len(k) > 1}


def ortaklik(a, b):
    if min(len(a), len(b)) < TEKRAR_MIN_KELIME:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def analiz(segler, bosluk_esigi, gorsel_araligi):
    olaylar = []

    for i, s in enumerate(segler):
        kel = kelimeler(s["metin"])
        # Boşluk
        if i + 1 < len(segler):
            ara = segler[i + 1]["bas"] - s["son"]
            if ara >= bosluk_esigi:
                olaylar.append({"bas": s["son"], "son": segler[i + 1]["bas"], "tur": "KES",
                                "neden": f"{ara:.1f} sn sessizlik", "metin": ""})
        # Yalnızca dolgudan oluşan parça
        if kel and all(k in DOLGU for k in kel):
            olaylar.append({"bas": s["bas"], "son": s["son"], "tur": "KES",
                            "neden": "Yalnızca dolgu ses", "metin": s["metin"]})
            continue
        dolgu = [k for k in kel if k in DOLGU]
        if len(dolgu) >= DOLGU_ESIGI:
            olaylar.append({"bas": s["bas"], "son": s["son"], "tur": "TEMİZLE",
                            "neden": "Dolgu: " + ", ".join(dolgu), "metin": s["metin"]})
        # Tekrar çekim: sonraki 1-2 parçayla benzerlik
        for j in (1, 2):
            if i + j < len(segler):
                sonraki = kelimeler(segler[i + j]["metin"])
                if ortaklik(icerik(kel), icerik(sonraki)) >= TEKRAR_BENZERLIK:
                    olaylar.append({"bas": s["bas"], "son": s["son"], "tur": "TEKRAR",
                                    "neden": f"{zaman_yaz(segler[i + j]['bas'])} anında yeniden söylenmiş; "
                                             "genelde son deneme tutulur",
                                    "metin": s["metin"]})
                    break
        # Ekran / grafik ihtiyacı
        kucuk = tr_kucuk(s["metin"])
        bulunan = [e for e in EKRAN_IFADE if e in kucuk]
        if bulunan:
            olaylar.append({"bas": s["bas"], "son": s["son"], "tur": "EKRAN",
                            "neden": "Görsel gösterilmesi gereken ifade: " + bulunan[0],
                            "metin": s["metin"]})
        elif any(ch.isdigit() for ch in s["metin"]):
            olaylar.append({"bas": s["bas"], "son": s["son"], "tur": "METİN",
                            "neden": "Sayı geçiyor; ekranda yazı/grafik düşün",
                            "metin": s["metin"]})

    # Uzun süre görsel değişiklik yoksa B-roll/zoom/kesme öner
    son_isaret = segler[0]["bas"]
    isaretli = {round(o["bas"], 1) for o in olaylar if o["tur"] in ("EKRAN", "METİN")}
    for s in segler:
        if round(s["bas"], 1) in isaretli:
            son_isaret = s["bas"]
            continue
        if s["bas"] - son_isaret >= gorsel_araligi:
            olaylar.append({"bas": s["bas"], "son": s["son"], "tur": "B-ROLL",
                            "neden": f"{gorsel_araligi:.0f}+ sn aynı görüntü; B-roll, zoom ya da açı değişikliği",
                            "metin": s["metin"]})
            son_isaret = s["bas"]

    olaylar.sort(key=lambda o: (o["bas"], o["tur"]))
    return olaylar


def ozet(segler, olaylar):
    toplam = segler[-1]["son"] - segler[0]["bas"]
    kesilecek = sum(o["son"] - o["bas"] for o in olaylar if o["tur"] == "KES")
    tekrar = sum(o["son"] - o["bas"] for o in olaylar if o["tur"] == "TEKRAR")
    sayac = {}
    for o in olaylar:
        sayac[o["tur"]] = sayac.get(o["tur"], 0) + 1
    return {"sure": toplam, "kesilecek_sn": kesilecek, "tekrar_sn": tekrar, "sayac": sayac}


def main():
    ap = argparse.ArgumentParser(description="Transkriptten kurgu listesi.")
    ap.add_argument("transkript", help="SRT, VTT ya da zaman damgalı TXT")
    ap.add_argument("--bosluk", type=float, default=1.5,
                    help="Bu kadar saniyeden uzun sessizlikleri işaretle (varsayılan 1.5)")
    ap.add_argument("--gorsel", type=float, default=20,
                    help="Bu kadar saniye görsel değişiklik yoksa B-roll öner (varsayılan 20)")
    ap.add_argument("--csv", help="Kurgu listesini CSV'ye yaz")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    try:
        segler = transkript_oku(a.transkript)
    except (OSError, ValueError) as e:
        sys.exit(f"Transkript okunamadı: {e}")

    olaylar = analiz(segler, a.bosluk, a.gorsel)
    oz = ozet(segler, olaylar)

    if a.json:
        print(json.dumps({"ozet": oz, "olaylar": olaylar}, ensure_ascii=False, indent=2))
        return

    if a.csv:
        with open(a.csv, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["baslangic", "bitis", "tur", "neden", "metin"])
            for o in olaylar:
                w.writerow([zaman_yaz(o["bas"], True), zaman_yaz(o["son"], True),
                            o["tur"], o["neden"], o["metin"]])
        print(f"CSV yazıldı: {a.csv}")

    print(f"# Kurgu listesi — {os.path.basename(a.transkript)}\n")
    print(f"Süre: {zaman_yaz(oz['sure'])} · Kesilebilecek sessizlik/dolgu: ~{oz['kesilecek_sn']:.0f} sn · "
          f"Tekrar çekim: ~{oz['tekrar_sn']:.0f} sn")
    print("Dağılım: " + ", ".join(f"{k} {v}" for k, v in sorted(oz["sayac"].items())) + "\n")
    print("| Zaman | Tür | Neden | Metin |")
    print("|---|---|---|---|")
    for o in olaylar:
        metin = (o["metin"][:70] + "…") if len(o["metin"]) > 70 else o["metin"]
        print(f"| {zaman_yaz(o['bas'])}–{zaman_yaz(o['son'])} | {o['tur']} | {o['neden']} | {metin.replace('|', '/')} |")
    print("\nNot: Liste öneridir; videoyu değiştirmez. Her kesimi kurgu programında dinleyerek onayla.")


if __name__ == "__main__":
    main()
