#!/usr/bin/env python3
"""Viral video karşılaştırıcı: elle toplanmış video listesinde sıra dışı performans
gösterenleri (outlier) bulur ve onları ortalamadan ayıran başlık/süre kalıplarını özetler.

API kullanmaz. Veriyi YouTube'da gezerek ya da kendi Studio dışa aktarımından
bir CSV'ye kendin yazarsın.

CSV sütunları (Türkçe ya da İngilizce adlar kabul edilir; yalnızca ilk ikisi zorunlu):
    baslik, goruntulenme, kanal, tarih (YYYY-AA-GG), sure (dd:ss), abone

Kullanım:
    python3 viral_karsilastir.py videolar.csv
    python3 viral_karsilastir.py videolar.csv --bugun 2026-12-11 --ilk 10
    python3 viral_karsilastir.py videolar.csv --json
"""
import argparse
import csv
import datetime as dt
import json
import re
import statistics
import sys

SUTUNLAR = {
    "baslik": ["baslik", "başlık", "title", "video title", "video başlığı"],
    "goruntulenme": ["goruntulenme", "görüntülenme", "izlenme", "views", "view count"],
    "kanal": ["kanal", "channel", "channel name"],
    "tarih": ["tarih", "yayın tarihi", "yayin tarihi", "published", "publish date", "date"],
    "sure": ["sure", "süre", "duration", "length"],
    "abone": ["abone", "subscribers", "subs"],
}
# Kanal medyanını güvenilir saymak için o kanaldan en az bu kadar video gerekir.
KANAL_MIN_VIDEO = 3
# Medyanın 3 katı ve üstü: yaygın kullanılan "outlier" eşiği.
OUTLIER_KAT = 3.0


def tr_kucuk(m):
    return m.replace("I", "ı").replace("İ", "i").lower()


def sayi(s):
    s = tr_kucuk((s or "").strip()).replace(" ", "")
    if not s:
        return None
    carpan = 1
    for son, c in (("milyar", 1e9), ("mr", 1e9), ("mn", 1e6), ("milyon", 1e6), ("b", 1e3), ("bin", 1e3),
                   ("k", 1e3), ("m", 1e6)):
        if s.endswith(son):
            carpan, s = c, s[: -len(son)]
            break
    if carpan == 1:
        s = s.replace(".", "").replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return float(s) * carpan
    except ValueError:
        return None


def sure_sn(s):
    s = (s or "").strip()
    if not s:
        return None
    try:
        t = 0.0
        for p in s.split(":"):
            t = t * 60 + float(p)
        return t
    except ValueError:
        return None


def tarih(s):
    s = (s or "").strip()
    for bicim in ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            return dt.datetime.strptime(s[:10], bicim).date()
        except ValueError:
            pass
    return None


def oku(yol):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        ornek = f.read(4096)
        f.seek(0)
        try:
            lehce = csv.Sniffer().sniff(ornek, delimiters=",;\t")
        except csv.Error:
            lehce = csv.excel
        r = csv.DictReader(f, dialect=lehce)
        harita = {}
        for b in r.fieldnames or []:
            for anahtar, adlar in SUTUNLAR.items():
                if tr_kucuk(b.strip()) in adlar and anahtar not in harita:
                    harita[anahtar] = b
        if "baslik" not in harita or "goruntulenme" not in harita:
            raise ValueError("CSV'de en az 'baslik' ve 'goruntulenme' sütunları olmalı. Bulunan: "
                             + ", ".join(r.fieldnames or []))
        videolar = []
        for satir in r:
            v = {
                "baslik": satir.get(harita["baslik"], "").strip(),
                "goruntulenme": sayi(satir.get(harita["goruntulenme"])),
                "kanal": satir.get(harita.get("kanal", ""), "").strip() or "(kanal yok)",
                "tarih": tarih(satir.get(harita.get("tarih", ""), "")),
                "sure": sure_sn(satir.get(harita.get("sure", ""), "")),
                "abone": sayi(satir.get(harita.get("abone", ""), "")),
            }
            if v["baslik"] and v["goruntulenme"] is not None:
                videolar.append(v)
        return videolar


def ozellikler(baslik):
    k = tr_kucuk(baslik)
    return {
        "sayi": bool(re.search(r"\d", baslik)),
        "soru": "?" in baslik or bool(re.search(r"\b(nasıl|neden|niye|ne zaman|hangi|how|why|what)\b", k)),
        "birinci_tekil": bool(re.search(r"(dım|dim|dum|düm|tım|tim|tum|tüm)\b|\bben\b|\bi\b", k)),
        "parantez": bool(re.search(r"[\(\[]", baslik)),
        "karsilastirma": bool(re.search(r"\b(vs|karşı|karşılaştır|yerine|mi yoksa)\b", k)),
        "olumsuz": bool(re.search(r"\b(hata|asla|yapma|kötü|yanlış|kaçın|never|mistake|stop)\b", k)),
        "uzunluk": len(baslik),
    }


def analiz(videolar, bugun):
    tum_medyan = statistics.median(v["goruntulenme"] for v in videolar)
    kanallar = {}
    for v in videolar:
        kanallar.setdefault(v["kanal"], []).append(v["goruntulenme"])
    for v in videolar:
        liste = kanallar[v["kanal"]]
        if len(liste) >= KANAL_MIN_VIDEO:
            v["referans"], v["referans_turu"] = statistics.median(liste), "kanal medyanı"
        elif v["abone"]:
            v["referans"], v["referans_turu"] = v["abone"], "abone sayısı"
        else:
            v["referans"], v["referans_turu"] = tum_medyan, "liste medyanı"
        v["kat"] = round(v["goruntulenme"] / max(1.0, v["referans"]), 2)
        if v["tarih"]:
            gun = max(1, (bugun - v["tarih"]).days)
            v["gunluk"] = round(v["goruntulenme"] / gun)
        v["ozellik"] = ozellikler(v["baslik"])

    sirali = sorted(videolar, key=lambda v: -v["kat"])
    ust = [v for v in sirali if v["kat"] >= OUTLIER_KAT]
    if len(ust) < 3:  # Eşiği geçen az ise en üst çeyreği kullan
        ust = sirali[: max(3, len(sirali) // 4)]
    diger = [v for v in sirali if v not in ust]

    def oran(grup, anahtar):
        return round(100 * sum(1 for v in grup if v["ozellik"][anahtar]) / len(grup)) if grup else 0

    kalip = {}
    for anahtar in ("sayi", "soru", "birinci_tekil", "parantez", "karsilastirma", "olumsuz"):
        kalip[anahtar] = {"ust_grup_%": oran(ust, anahtar), "diger_%": oran(diger, anahtar)}
    kalip["ortalama_baslik_uzunlugu"] = {
        "ust_grup": round(statistics.mean(v["ozellik"]["uzunluk"] for v in ust)) if ust else 0,
        "diger": round(statistics.mean(v["ozellik"]["uzunluk"] for v in diger)) if diger else 0,
    }
    sureli_u = [v["sure"] for v in ust if v["sure"]]
    sureli_d = [v["sure"] for v in diger if v["sure"]]
    if sureli_u and sureli_d:
        kalip["medyan_sure_dk"] = {"ust_grup": round(statistics.median(sureli_u) / 60, 1),
                                   "diger": round(statistics.median(sureli_d) / 60, 1)}
    return sirali, ust, kalip


ETIKET = {
    "sayi": "Başlıkta sayı", "soru": "Soru/nasıl-neden", "birinci_tekil": "Birinci tekil (denedim, yaptım)",
    "parantez": "Parantez/köşeli ek", "karsilastirma": "Karşılaştırma (vs, yerine)",
    "olumsuz": "Olumsuz çerçeve (hata, asla)",
}


def main():
    ap = argparse.ArgumentParser(description="Viral video karşılaştırıcı.")
    ap.add_argument("csv")
    ap.add_argument("--bugun", help="Günlük görüntülenme için bugünün tarihi (YYYY-AA-GG)")
    ap.add_argument("--ilk", type=int, default=10, help="Listelenecek video sayısı")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    bugun = tarih(a.bugun) if a.bugun else dt.date.today()
    try:
        videolar = oku(a.csv)
    except (OSError, ValueError) as e:
        sys.exit(f"Hata: {e}")
    if len(videolar) < 5:
        sys.exit("Anlamlı karşılaştırma için en az 5 video gerekli (tercihen 20+).")

    sirali, ust, kalip = analiz(videolar, bugun)

    if a.json:
        def temiz(v):
            v = dict(v)
            v["tarih"] = v["tarih"].isoformat() if v["tarih"] else None
            return v
        print(json.dumps({"siralama": [temiz(v) for v in sirali[: a.ilk]], "kalip": kalip},
                         ensure_ascii=False, indent=2))
        return

    print(f"# Viral karşılaştırma — {len(videolar)} video\n")
    print("| # | Kat | Görüntülenme | Referans | Başlık |")
    print("|---|---|---|---|---|")
    for i, v in enumerate(sirali[: a.ilk], 1):
        gor = f"{int(v['goruntulenme']):,}".replace(",", ".")
        print(f"| {i} | {v['kat']}× | {gor} | {v['referans_turu']} | {v['baslik'][:70].replace('|', '/')} |")
    print(f"\n## Üst grubu ({len(ust)} video) diğerlerinden ayıran kalıplar\n")
    for anahtar, ad in ETIKET.items():
        u, d = kalip[anahtar]["ust_grup_%"], kalip[anahtar]["diger_%"]
        isaret = "↑" if u - d >= 15 else ("↓" if d - u >= 15 else "·")
        print(f"- {ad}: üst %{u} / diğer %{d} {isaret}")
    bu = kalip["ortalama_baslik_uzunlugu"]
    print(f"- Ortalama başlık uzunluğu: üst {bu['ust_grup']} / diğer {bu['diger']} karakter")
    if "medyan_sure_dk" in kalip:
        ms = kalip["medyan_sure_dk"]
        print(f"- Medyan süre: üst {ms['ust_grup']} dk / diğer {ms['diger']} dk")
    print("\nNot: Küçük örneklemde kalıplar tesadüf olabilir. ↑/↓ yalnızca 15+ puan farkı gösterir. "
          "Konuyu kopyalama; işe yarayan yapıyı kendi açınla uyarla.")


if __name__ == "__main__":
    main()
