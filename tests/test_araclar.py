#!/usr/bin/env python3
"""Araçların duman testleri. Çalıştır: python3 tests/test_araclar.py

Yalnızca standart kütüphane (unittest). İnternet gerekmez.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

KOK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
B = os.path.join(KOK, "skills")
O = os.path.join(KOK, "ornekler")


def calistir(*arg, beklenen_kod=0):
    s = subprocess.run([sys.executable, *arg], capture_output=True, text=True, encoding="utf-8")
    if s.returncode != beklenen_kod:
        raise AssertionError(f"Kod {s.returncode}: {arg}\n{s.stdout}\n{s.stderr}")
    return s.stdout


class SkillYapisi(unittest.TestCase):
    def test_frontmatter(self):
        adlar = sorted(os.listdir(B))
        self.assertEqual(len(adlar), 12)
        for ad in adlar:
            with open(os.path.join(B, ad, "SKILL.md"), encoding="utf-8") as f:
                metin = f.read()
            m = re.match(r"^---\nname: (.+)\ndescription: (.+)\n---\n", metin)
            self.assertIsNotNone(m, ad)
            self.assertEqual(m.group(1), ad)
            self.assertRegex(ad, r"^[a-z0-9-]{1,64}$")
            self.assertNotRegex(ad, "claude|anthropic")
            self.assertLessEqual(len(m.group(2)), 1024, ad)
            self.assertNotIn("<", m.group(2))
            self.assertLess(metin.count("\n"), 500, ad)

    def test_manifestler(self):
        with open(os.path.join(KOK, ".claude-plugin", "plugin.json"), encoding="utf-8") as f:
            p = json.load(f)
        with open(os.path.join(KOK, ".claude-plugin", "marketplace.json"), encoding="utf-8") as f:
            m = json.load(f)
        self.assertEqual(p["name"], m["plugins"][0]["name"])

    def test_ag_kullanimi_yok(self):
        yasak = re.compile(r"\b(urllib|requests|http\.client|socket|webbrowser)\b")
        for kok, _, dosyalar in os.walk(B):
            for d in dosyalar:
                if d.endswith(".py"):
                    with open(os.path.join(kok, d), encoding="utf-8") as f:
                        self.assertIsNone(yasak.search(f.read()), d)


class Araclar(unittest.TestCase):
    def test_kanca(self):
        out = json.loads(calistir(f"{B}/yt-kanca/scripts/kanca_puanla.py",
                                  "--dosya", f"{O}/ornek_kancalar.txt", "--json"))
        puan = {s["varyant"]: s["puan"] for s in out}
        self.assertGreater(puan[2], puan[1])          # güçlü kanca > selamlamayla açılan
        self.assertLess(puan[1], 40)

    def test_baslik(self):
        out = json.loads(calistir(f"{B}/yt-baslik-kucukresim/scripts/baslik_kontrol.py",
                                  "--csv", f"{O}/ornek_baslik_adaylari.csv", "--json"))
        self.assertEqual(max(out, key=lambda s: s["puan"])["sira"], 1)
        self.assertTrue(any("100 karakter" in x for x in out[2]["sorunlar"]))

    def test_kurgu(self):
        out = json.loads(calistir(f"{B}/yt-kurgu-notlari/scripts/transkript_kurgu.py",
                                  f"{O}/ornek_video.srt", "--json"))
        turler = {o["tur"] for o in out["olaylar"]}
        self.assertTrue({"KES", "TEKRAR", "EKRAN", "TEMİZLE"} <= turler)

    def test_kurgu_duz_metin(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("00:00 Merhaba bugün bir şey deneyeceğiz\n00:05 ıı\n00:09 Bakın ekranda sonuç\n")
        out = json.loads(calistir(f"{B}/yt-kurgu-notlari/scripts/transkript_kurgu.py", f.name, "--json"))
        self.assertTrue(out["olaylar"])

    def test_tutma(self):
        out = json.loads(calistir(f"{B}/yt-izleyici-tutma/scripts/tutma_oku.py",
                                  f"{O}/ornek_tutma.csv", "--sure", "2:12", "--json"))
        self.assertEqual(out["okunan_sutunlar"]["konum_birimi"], "yuzde")
        self.assertTrue(any(45 <= d["bas"] <= 56 for d in out["dususler"]))  # %40'taki düşüş = ~53 sn

    def test_tutma_sure_eksik(self):
        calistir(f"{B}/yt-izleyici-tutma/scripts/tutma_oku.py", f"{O}/ornek_tutma.csv", beklenen_kod=1)

    def test_bolum(self):
        out = calistir(f"{B}/yt-bolumler/scripts/bolum_olustur.py", "oner", f"{O}/ornek_video.srt",
                       "--min-sure", "20")
        self.assertIn("00:00 Giriş", out)
        calistir(f"{B}/yt-bolumler/scripts/bolum_olustur.py", "dogrula", f"{O}/ornek_bolumler.txt")
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8") as f:
            f.write("00:05 Giriş\n00:10 İkinci\n")
        calistir(f"{B}/yt-bolumler/scripts/bolum_olustur.py", "dogrula", f.name, beklenen_kod=1)

    def test_viral(self):
        out = json.loads(calistir(f"{B}/yt-viral-arastirma/scripts/viral_karsilastir.py",
                                  f"{O}/ornek_videolar.csv", "--bugun", "2026-12-11", "--json"))
        self.assertTrue(out["siralama"][0]["baslik"].startswith("F Klavyeye"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
