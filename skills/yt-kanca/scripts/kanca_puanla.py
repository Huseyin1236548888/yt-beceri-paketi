#!/usr/bin/env python3
"""Kanca (videonun ilk 5-20 saniyesi) puanlayıcı.

Yalnızca Python standart kütüphanesi kullanır. İnternete bağlanmaz.

Kullanım:
    python3 kanca_puanla.py "Kanca metni..."
    python3 kanca_puanla.py --dosya kancalar.txt        # varyantlar '---' satırıyla ayrılır
    echo "metin" | python3 kanca_puanla.py -
    python3 kanca_puanla.py --dosya kancalar.txt --json

Puan 0-100 arasıdır ve sezgisel bir kontrol listesidir, kesin hüküm değildir.
Asıl ölçü yayın sonrası ilk 30 saniyedeki izleyici tutmadır.
"""
import argparse
import json
import re
import sys

# Türkçe ortalama konuşma hızı yaklaşık 130-150 kelime/dakika. Kancayı süreye
# çevirmek için orta değer olan 2.3 kelime/saniye kullanılır.
KELIME_SANIYE = 2.3
# İyi kancalar çoğunlukla 8-20 saniye sürer: vaadi verecek kadar uzun,
# izleyiciyi bekletmeyecek kadar kısa.
IDEAL_SURE = (8, 20)
# Bir kanca cümlesi 15 kelimeyi geçince sesli okunurken nefes ve vurgu dağılır.
MAKS_CUMLE_KELIME = 15

ZAYIF_ACILISLAR = [
    "merhaba arkadaşlar", "selam arkadaşlar", "merhabalar", "herkese merhaba",
    "kanalıma hoş geldiniz", "kanalıma hoşgeldiniz", "kanala hoş geldiniz",
    "bugünkü videoda", "bu videoda", "bugün sizlere", "bugün sizinle",
    "videoya başlamadan önce", "başlamadan önce", "abone olmayı unutmayın",
    "beğenmeyi unutmayın", "zili açmayı", "uzun zamandır video",
    "nasılsınız", "hi guys", "hey guys", "welcome back", "in this video",
    "today i'm going to", "before we start", "don't forget to subscribe",
]
# Kök eşleşmesi: kelime bu köklerden biriyle BAŞLIYORSA sayılır ("hatalar", "herkesin").
MERAK_KOK = [
    "nasıl", "neden", "niye", "sır", "hata", "kimse", "herkes", "gerçek", "sonunda",
    "dene", "test", "kazan", "kaybet", "bedava", "ücretsiz", "ucuz", "pahalı", "asla",
    "yasak", "gizli", "kanıt", "sonuç", "fark", "değiş", "öğren", "keşfet", "bilmiyor",
    "yüzünden", "yöntem", "işe yara", "pişman",
    "how", "why", "secret", "mistake", "nobody", "everyone", "tested", "finally",
]
MERAK_IFADE = ["en iyi", "en kötü", "ilk kez", "tek bir", "kimsenin bilmediği"]
# Birinci tekil geçmiş zaman ("yaptım", "çıkardım") kişisel sonuç/hikâye sinyalidir.
SONUC_EK = re.compile(r"(dım|dim|dum|düm|tım|tim|tum|tüm)$")
GERILIM = [
    "ama", "fakat", "ancak", "oysa", "rağmen", "yerine", "değil", "aksine",
    "sorun", "problem", "risk", "tehlike", "yanlış", "but", "instead", "wrong",
]
HITAP_KELIME = {
    "sen", "sana", "seni", "senin", "sende", "senden", "siz", "size", "sizi",
    "sizin", "sizde", "sizden", "you", "your",
}
HITAP_EK = re.compile(
    r"(ıyorsun|iyorsun|uyorsun|üyorsun|ıyorsunuz|iyorsunuz|uyorsunuz|üyorsunuz|"
    r"sanız|seniz|malısın|melisin|malısınız|melisiniz|rsan|rsen|"
    r"abilirsin|ebilirsin|abilirsiniz|ebilirsiniz)$"
)
DOLGU = {
    "yani", "şey", "işte", "aslında", "falan", "filan", "hani", "açıkçası",
    "ıı", "ee", "eee", "ımm", "hmm", "um", "uh", "like",
}
SAYI_KELIME = {
    "bir", "iki", "üç", "dört", "beş", "altı", "yedi", "sekiz", "dokuz", "on",
    "yirmi", "otuz", "kırk", "elli", "yüz", "bin", "milyon", "yarım",
}
SAYI_DESEN = r"(\d+(?:[.,]\d+)?|" + "|".join(sorted(SAYI_KELIME - {"bir"})) + r")"
BIRIM = re.compile(SAYI_DESEN + r"['’]?\w{0,4}\s*(%|tl\b|lira|dakika|dk\b|saniye|sn\b|saat|gün|hafta|ay\b|yıl|"
                   r"kilo|kg\b|kelime|kat|kişi|video|abone)|[₺$€%]\s*\d|\d\s*[₺$€%]")


def tr_kucuk(metin):
    """Türkçe'ye uygun küçük harfe çevirir (I -> ı, İ -> i)."""
    return metin.replace("I", "ı").replace("İ", "i").lower()


def kelimeler(metin):
    return re.findall(r"[\wçğıöşüâîû']+", tr_kucuk(metin))


def cumleler(metin):
    parcalar = re.split(r"(?<=[.!?…])\s+|\n+", metin.strip())
    return [p for p in parcalar if p.strip()]


def icerir(metin_kucuk, ifadeler):
    bulunan = []
    for ifade in ifadeler:
        if re.search(r"(?<![\wçğıöşü])" + re.escape(ifade) + r"(?![\wçğıöşü])", metin_kucuk):
            bulunan.append(ifade)
    return bulunan


def puanla(metin):
    kucuk = tr_kucuk(metin)
    kel = kelimeler(metin)
    cum = cumleler(metin)
    sure = len(kel) / KELIME_SANIYE if kel else 0
    detay = {}
    oneriler = []

    # 1) Uzunluk (15)
    if not kel:
        return {"puan": 0, "detay": {}, "oneriler": ["Kanca metni boş."]}
    if IDEAL_SURE[0] <= sure <= IDEAL_SURE[1]:
        p = 15
    elif sure < IDEAL_SURE[0]:
        p = max(5, int(15 * sure / IDEAL_SURE[0]))
        oneriler.append("Kanca çok kısa olabilir: vaadi ve neden izlemeleri gerektiğini netleştir.")
    else:
        fazla = sure - IDEAL_SURE[1]
        p = max(0, 15 - int(fazla))
        oneriler.append(f"Kanca yaklaşık {sure:.0f} sn. 20 sn altına indir; vaadi ilk cümleye taşı.")
    detay["uzunluk"] = {"puan": p, "maks": 15, "kelime": len(kel), "tahmini_sn": round(sure, 1)}

    # 2) Zayıf açılış (20) - yalnızca ilk ~12 kelimeye bakılır
    ilk = " ".join(kel[:12])
    zayif = icerir(ilk, ZAYIF_ACILISLAR)
    zayif_tum = icerir(kucuk, ["abone olmayı unutmayın", "beğenmeyi unutmayın", "zili açmayı",
                               "don't forget to subscribe"])
    p = 20 - 12 * len(zayif) - 6 * len(zayif_tum)
    p = max(0, p)
    if zayif:
        oneriler.append("Selamlama/kanal tanıtımıyla açılıyor (" + ", ".join(zayif) +
                        "). Doğrudan vaatle ya da en çarpıcı anla başla.")
    if zayif_tum:
        oneriler.append("Kancada abone/beğeni çağrısı var; bunu değer verdikten sonraya taşı.")
    detay["zayif_acilis"] = {"puan": p, "maks": 20, "bulunan": zayif + zayif_tum}

    # 3) Merak / vaat (20) - ilk iki cümlede
    ilk_iki = tr_kucuk(" ".join(cum[:2]))
    ilk_iki_kel = kelimeler(ilk_iki)
    merak = [k for k in ilk_iki_kel if any(k.startswith(kok) for kok in MERAK_KOK)]
    merak += icerir(ilk_iki, MERAK_IFADE)
    merak += [k for k in ilk_iki_kel if SONUC_EK.search(k) and len(k) > 4][:1]
    soru = "?" in " ".join(cum[:2])
    p = min(20, 7 * len(set(merak)) + (6 if soru else 0))
    if p < 12:
        oneriler.append("İlk iki cümlede net bir vaat ya da merak boşluğu yok. "
                        "İzleyici sonunda ne öğrenecek/görecek, açıkça söyle.")
    detay["merak_vaat"] = {"puan": p, "maks": 20, "bulunan": sorted(set(merak)), "soru_var": soru}

    # 4) Somutluk (15)
    sayilar = len(re.findall(r"\d", metin)) > 0
    sayi_kel = [k for k in kel if k in SAYI_KELIME and k != "bir"]
    birim = bool(BIRIM.search(kucuk))
    p = (8 if sayilar or sayi_kel else 0) + (7 if birim else 0)
    if p < 8:
        oneriler.append("Somut bir sayı, süre, tutar ya da sonuç ekle (\"30 günde\", \"₺4.000\", \"3 hata\").")
    detay["somutluk"] = {"puan": p, "maks": 15}

    # 5) İzleyiciye hitap (10)
    hitap = [k for k in kel if k in HITAP_KELIME or HITAP_EK.search(k)]
    p = 10 if hitap else 0
    if not hitap:
        oneriler.append("İzleyiciye doğrudan hitap et (\"sen de ... yapıyorsan\").")
    detay["hitap"] = {"puan": p, "maks": 10, "ornek": hitap[:3]}

    # 6) Gerilim / karşıtlık (10)
    ger = icerir(kucuk, GERILIM)
    p = min(10, 5 * len(ger))
    if not ger:
        oneriler.append("Bir karşıtlık ya da risk ekle (\"herkes X sanıyor ama...\").")
    detay["gerilim"] = {"puan": p, "maks": 10, "bulunan": ger}

    # 7) Akıcılık (10)
    uzun = [c for c in cum if len(kelimeler(c)) > MAKS_CUMLE_KELIME]
    dolgu = [k for k in kel if k in DOLGU]
    p = max(0, 10 - 4 * len(uzun) - 3 * len(dolgu))
    if uzun:
        oneriler.append(f"{len(uzun)} cümle {MAKS_CUMLE_KELIME} kelimeyi aşıyor; böl.")
    if dolgu:
        oneriler.append("Dolgu kelimelerini çıkar: " + ", ".join(sorted(set(dolgu))) + ".")
    detay["akicilik"] = {"puan": p, "maks": 10, "uzun_cumle": len(uzun), "dolgu": dolgu}

    toplam = sum(d["puan"] for d in detay.values())
    return {"puan": toplam, "detay": detay, "oneriler": oneriler}


def varyantlari_oku(args):
    if args.dosya:
        with open(args.dosya, encoding="utf-8-sig") as f:
            icerik = f.read()
    elif args.metin == ["-"]:
        icerik = sys.stdin.read()
    elif args.metin:
        return [" ".join(args.metin)]
    else:
        return []
    parcalar = re.split(r"^\s*---+\s*$", icerik, flags=re.M)
    return [p.strip() for p in parcalar if p.strip()]


def main():
    ap = argparse.ArgumentParser(description="YouTube kancası puanlayıcı (0-100).")
    ap.add_argument("metin", nargs="*", help="Kanca metni ya da stdin için '-'")
    ap.add_argument("--dosya", help="Varyantları '---' satırıyla ayıran metin dosyası")
    ap.add_argument("--json", action="store_true", help="JSON çıktısı ver")
    args = ap.parse_args()

    try:
        varyantlar = varyantlari_oku(args)
    except OSError as e:
        sys.exit(f"Dosya okunamadı: {e}")
    if not varyantlar:
        ap.print_help()
        sys.exit(1)

    sonuclar = []
    for i, v in enumerate(varyantlar, 1):
        s = puanla(v)
        s["varyant"] = i
        s["metin"] = v
        sonuclar.append(s)

    if args.json:
        print(json.dumps(sonuclar, ensure_ascii=False, indent=2))
        return

    for s in sorted(sonuclar, key=lambda x: -x["puan"]):
        print(f"\n=== Varyant {s['varyant']} — {s['puan']}/100 ===")
        print(s["metin"][:300] + ("…" if len(s["metin"]) > 300 else ""))
        for ad, d in s["detay"].items():
            print(f"  {ad:<13} {d['puan']:>2}/{d['maks']}")
        if s["oneriler"]:
            print("  Öneriler:")
            for o in s["oneriler"]:
                print("   - " + o)
    if len(sonuclar) > 1:
        en = max(sonuclar, key=lambda x: x["puan"])
        print(f"\nEn yüksek puan: Varyant {en['varyant']} ({en['puan']}/100). "
              "Puan bir kontrol listesidir; son kararı sesli okuyarak ver.")


if __name__ == "__main__":
    main()
