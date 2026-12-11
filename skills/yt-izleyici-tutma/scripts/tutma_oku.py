#!/usr/bin/env python3
"""İzleyici tutma (audience retention) CSV okuyucu.

YouTube Studio'dan elle dışa aktardığın CSV'yi okur; API ya da hesap bağlantısı gerekmez.
Sütun adları dile ve sürüme göre değiştiği için konum ve tutma sütunlarını otomatik
bulmaya çalışır; bulamazsa --konum-sutunu / --tutma-sutunu ile belirtebilirsin.

Kullanım:
    python3 tutma_oku.py tutma.csv --sure 8:42
    python3 tutma_oku.py tutma.csv --sure 522 --transkript video.srt
    python3 tutma_oku.py tutma.csv --sure 8:42 --json

Konum değerleri saniye, 'dd:ss', 0-1 arası oran ya da yüzde olabilir.
Tutma değerleri 0-1 arası oran ya da yüzde olabilir (%100 üstü = yeniden izleme).
"""
import argparse
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from transkript import transkript_oku, zaman_yaz, zaman_ayristir, tr_kucuk  # noqa: E402

KONUM_IPUCU = ["position", "konum", "zaman", "time", "süre", "saniye", "second", "an"]
TUTMA_IPUCU = ["retention", "tutma", "izleyici", "audience", "elde", "izlenme", "watching"]
# Düşüş penceresi: videonun %3'ü ya da en az 5 sn. Daha kısa pencere gürültüye,
# daha uzunu gerçek düşüşü yaymaya yol açar.
PENCERE_ORAN = 0.03
PENCERE_MIN_SN = 5
# İlk 30 saniye "giriş" kaybı olarak ayrıca raporlanır; genel düşüş taramasına girmez.
GIRIS_SN = 30
# 1 puandan küçük değişimler örnekleme gürültüsüdür; raporlanmaz.
ANLAMLI_PUAN = 1.0


def sayi(s):
    s = (s or "").strip().replace("%", "").replace(" ", "")
    if not s:
        return None
    if ":" in s:
        return zaman_ayristir(s)
    if "," in s and "." not in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def sutun_bul(basliklar, ipuclari, haric=None):
    for b in basliklar:
        if b == haric:
            continue
        k = tr_kucuk(b)
        if any(re.search(r"(?<![a-zçğıöşü])" + re.escape(i), k) for i in ipuclari):
            return b
    return None


def csv_oku(yol, konum_s, tutma_s):
    with open(yol, encoding="utf-8-sig", newline="") as f:
        ornek = f.read(4096)
        f.seek(0)
        try:
            lehce = csv.Sniffer().sniff(ornek, delimiters=",;\t")
        except csv.Error:
            lehce = csv.excel
        r = csv.DictReader(f, dialect=lehce)
        basliklar = r.fieldnames or []
        satirlar = list(r)
    konum_s = konum_s or sutun_bul(basliklar, KONUM_IPUCU)
    tutma_s = tutma_s or sutun_bul(basliklar, TUTMA_IPUCU, haric=konum_s)
    if not konum_s or not tutma_s:
        raise ValueError("Konum/tutma sütunları bulunamadı. Mevcut sütunlar: " + ", ".join(basliklar) +
                         ". --konum-sutunu ve --tutma-sutunu ile belirt.")
    noktalar = []
    for s in satirlar:
        x, y = sayi(s.get(konum_s)), sayi(s.get(tutma_s))
        if x is not None and y is not None:
            noktalar.append((x, y, "%" in (s.get(konum_s) or "")))
    if len(noktalar) < 5:
        raise ValueError("Yeterli veri noktası yok (en az 5 satır gerekli).")
    return noktalar, konum_s, tutma_s


def normallestir(noktalar, konum_s, tutma_s, sure):
    xs = [p[0] for p in noktalar]
    ys = [p[1] for p in noktalar]
    yuzde_baslik = any(t in tr_kucuk(konum_s) for t in ["%", "percent", "yüzde", "oran"])
    # Konumu saniyeye çevir
    if max(xs) <= 1.0001:
        tur = "oran"
    elif yuzde_baslik or any(p[2] for p in noktalar) or (max(xs) <= 100.0001 and sure and sure > 100 * 1.5):
        tur = "yuzde"
    else:
        tur = "saniye"
    if tur != "saniye" and not sure:
        raise ValueError("Konum değerleri oran/yüzde; saniyeye çevirmek için --sure ver (ör. 8:42).")
    if tur == "oran":
        xs = [x * sure for x in xs]
    elif tur == "yuzde":
        xs = [x / 100 * sure for x in xs]
    # Tutmayı orana çevir
    if max(ys) > 1.5 or "%" in tutma_s:
        ys = [y / 100 for y in ys]
    cift = sorted(zip(xs, ys))
    return [c[0] for c in cift], [c[1] for c in cift], tur


def deger(xs, ys, t):
    if t <= xs[0]:
        return ys[0]
    for i in range(1, len(xs)):
        if xs[i] >= t:
            x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
            return y0 if x1 == x0 else y0 + (y1 - y0) * (t - x0) / (x1 - x0)
    return ys[-1]


def analiz(xs, ys, sure, n_dusus):
    sure = sure or xs[-1]
    sonuc = {"sure_sn": sure}
    # Ortalama izlenme yüzdesi: eğrinin altındaki alan / süre
    alan = sum((xs[i] - xs[i - 1]) * (ys[i] + ys[i - 1]) / 2 for i in range(1, len(xs)))
    sonuc["ortalama_izlenme_yuzdesi"] = round(100 * alan / max(1e-9, xs[-1] - xs[0]), 1)
    sonuc["kontrol_noktalari"] = {
        "baslangic": round(100 * ys[0], 1),
        "30sn": round(100 * deger(xs, ys, 30), 1),
        "60sn": round(100 * deger(xs, ys, 60), 1),
        "%25": round(100 * deger(xs, ys, 0.25 * sure), 1),
        "%50": round(100 * deger(xs, ys, 0.50 * sure), 1),
        "%75": round(100 * deger(xs, ys, 0.75 * sure), 1),
        "son": round(100 * ys[-1], 1),
    }
    sonuc["giris_kaybi_puan"] = round(100 * (ys[0] - deger(xs, ys, min(GIRIS_SN, sure))), 1)

    pencere = max(PENCERE_MIN_SN, PENCERE_ORAN * sure)
    adim = max(1.0, pencere / 3)
    dususler, yukselisler = [], []
    t = GIRIS_SN
    while t + pencere <= sure * 0.97:   # son %3 (bitiş ekranı) doğal düşüştür
        fark = deger(xs, ys, t + pencere) - deger(xs, ys, t)
        if fark < -ANLAMLI_PUAN / 100:
            dususler.append((fark, t, t + pencere))
        elif fark > ANLAMLI_PUAN / 100:
            yukselisler.append((fark, t, t + pencere))
        t += adim

    def secici(liste, ters):
        liste = sorted(liste, key=lambda x: x[0], reverse=ters)
        secilen = []
        for f, a, b in liste:
            if all(abs(a - s[1]) >= pencere for s in secilen):
                secilen.append((f, a, b))
            if len(secilen) >= n_dusus:
                break
        return sorted(secilen, key=lambda x: x[1])

    sonuc["dususler"] = [{"bas": a, "son": b, "kayip_puan": round(-100 * f, 1)} for f, a, b in secici(dususler, False)]
    sonuc["yukselisler"] = [{"bas": a, "son": b, "artis_puan": round(100 * f, 1)} for f, a, b in secici(yukselisler, True)]
    return sonuc


def metin_ekle(sonuc, segler):
    def aralik(a, b):
        parcalar = [s["metin"] for s in segler if s["son"] >= a - 3 and s["bas"] <= b]
        m = " ".join(parcalar)
        return (m[:160] + "…") if len(m) > 160 else m
    for d in sonuc["dususler"] + sonuc["yukselisler"]:
        d["o_anda_soylenen"] = aralik(d["bas"], d["son"])


def main():
    ap = argparse.ArgumentParser(description="İzleyici tutma CSV analizi.")
    ap.add_argument("csv")
    ap.add_argument("--sure", help="Video süresi: saniye ya da dd:ss (konum yüzde ise gerekli)")
    ap.add_argument("--konum-sutunu")
    ap.add_argument("--tutma-sutunu")
    ap.add_argument("--transkript", help="Düşüş anlarında ne söylendiğini göstermek için SRT/VTT/TXT")
    ap.add_argument("--adet", type=int, default=5, help="Gösterilecek en büyük düşüş sayısı")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    sure = zaman_ayristir(a.sure) if a.sure else None
    try:
        noktalar, ks, ts = csv_oku(a.csv, a.konum_sutunu, a.tutma_sutunu)
        xs, ys, tur = normallestir(noktalar, ks, ts, sure)
    except (OSError, ValueError) as e:
        sys.exit(f"Hata: {e}")
    sonuc = analiz(xs, ys, sure, a.adet)
    sonuc["okunan_sutunlar"] = {"konum": ks, "tutma": ts, "konum_birimi": tur}
    if a.transkript:
        try:
            metin_ekle(sonuc, transkript_oku(a.transkript))
        except (OSError, ValueError) as e:
            print(f"Uyarı: transkript okunamadı ({e})", file=sys.stderr)

    if a.json:
        print(json.dumps(sonuc, ensure_ascii=False, indent=2))
        return
    k = sonuc["kontrol_noktalari"]
    print(f"# İzleyici tutma özeti ({zaman_yaz(sonuc['sure_sn'])})")
    print(f"Okunan sütunlar: konum='{ks}' ({tur}), tutma='{ts}'\n")
    print(f"Ortalama izlenme yüzdesi (tahmini): %{sonuc['ortalama_izlenme_yuzdesi']}")
    print(f"İlk 30 sn kaybı: {sonuc['giris_kaybi_puan']} puan")
    print("Kontrol noktaları: " + " · ".join(f"{a}: %{b}" for a, b in k.items()) + "\n")
    print("## En büyük düşüşler")
    for d in sonuc["dususler"]:
        print(f"- {zaman_yaz(d['bas'])}–{zaman_yaz(d['son'])}: −{d['kayip_puan']} puan")
        if d.get("o_anda_soylenen"):
            print(f"    “{d['o_anda_soylenen']}”")
    if sonuc["yukselisler"]:
        print("\n## Yükselişler (yeniden izlenen / ileri sarılıp gelinen yerler)")
        for d in sonuc["yukselisler"]:
            print(f"- {zaman_yaz(d['bas'])}–{zaman_yaz(d['son'])}: +{d['artis_puan']} puan")
            if d.get("o_anda_soylenen"):
                print(f"    “{d['o_anda_soylenen']}”")
    print("\nNot: Rakamlar dışa aktarılan örneklemden hesaplanır; Studio'daki değerlerle küçük farklar olabilir.")


if __name__ == "__main__":
    main()
