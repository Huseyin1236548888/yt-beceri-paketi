"""Ortak transkript okuyucu: SRT, VTT ve zaman damgalı düz metin.

Her beceri klasörü kendi kendine yetsin diye bu dosyanın aynısı
yt-kurgu-notlari, yt-bolumler ve yt-izleyici-tutma içinde bulunur.

Desteklenen düz metin biçimleri (satır başında zaman damgası):
    00:12 Metin
    [01:02:03] Metin
    1:05 - Metin
"""
import re

# Son satırın bitişini tahmin etmek için Türkçe ortalama konuşma hızı (kelime/sn).
KELIME_SANIYE = 2.3


def zaman_ayristir(s):
    """'01:02:03,500', '1:02.5', '62' gibi değerleri saniyeye çevirir."""
    s = s.strip().replace(",", ".")
    toplam = 0.0
    for p in s.split(":"):
        toplam = toplam * 60 + float(p)
    return toplam


def zaman_yaz(sn, ms=False):
    sn = max(0.0, sn)
    s = int(sn)
    h, m, kalan = s // 3600, (s % 3600) // 60, s % 60
    temel = f"{h}:{m:02d}:{kalan:02d}" if h else f"{m:02d}:{kalan:02d}"
    if ms:
        temel += f".{int(round((sn - s) * 1000)):03d}"
    return temel


def _temizle(metin):
    metin = re.sub(r"<[^>]+>", "", metin)          # VTT/SRT etiketleri
    metin = re.sub(r"\{\\[^}]*\}", "", metin)       # SSA tarzı etiketler
    return re.sub(r"\s+", " ", metin).strip()


def transkript_oku(yol):
    """[{'bas': sn, 'son': sn, 'metin': str}, ...] döndürür."""
    with open(yol, encoding="utf-8-sig") as f:
        metin = f.read().replace("\r", "")

    segler = []
    if "-->" in metin:
        for blok in re.split(r"\n\s*\n", metin):
            satirlar = [s for s in blok.strip().split("\n") if s.strip()]
            for i, s in enumerate(satirlar):
                if "-->" in s:
                    a, b = s.split("-->", 1)
                    try:
                        bas = zaman_ayristir(a)
                        son = zaman_ayristir(b.strip().split()[0])
                    except (ValueError, IndexError):
                        break
                    yazi = _temizle(" ".join(satirlar[i + 1:]))
                    if yazi:
                        segler.append({"bas": bas, "son": son, "metin": yazi})
                    break
        # YouTube otomatik VTT'lerindeki kayan tekrarları temizle
        temiz = []
        for s in segler:
            if temiz and s["metin"] == temiz[-1]["metin"]:
                temiz[-1]["son"] = max(temiz[-1]["son"], s["son"])
                continue
            if temiz and s["metin"].startswith(temiz[-1]["metin"] + " "):
                s = dict(s, metin=s["metin"][len(temiz[-1]["metin"]):].strip())
            temiz.append(s)
        segler = temiz
    else:
        rx = re.compile(r"^\s*\[?(\d{1,2}:\d{2}(?::\d{2})?(?:[.,]\d+)?)\]?\s*[-–—:]?\s*(.*)$")
        for satir in metin.split("\n"):
            m = rx.match(satir)
            if m and m.group(2).strip():
                segler.append({"bas": zaman_ayristir(m.group(1)), "son": None,
                               "metin": _temizle(m.group(2))})
            elif segler and satir.strip():
                segler[-1]["metin"] += " " + _temizle(satir)
        for i, s in enumerate(segler):
            if i + 1 < len(segler):
                s["son"] = segler[i + 1]["bas"]
            else:
                s["son"] = s["bas"] + max(1.0, len(s["metin"].split()) / KELIME_SANIYE)

    if not segler:
        raise ValueError("Transkriptte zaman damgası bulunamadı. SRT/VTT ya da "
                         "'00:12 metin' biçiminde satırlar gerekli.")
    segler.sort(key=lambda s: s["bas"])
    return segler


def tr_kucuk(m):
    return m.replace("I", "ı").replace("İ", "i").lower()


def kelimeler(m):
    return re.findall(r"[\wçğıöşüâîû']+", tr_kucuk(m))
