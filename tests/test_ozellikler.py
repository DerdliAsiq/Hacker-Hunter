"""İpucu, envanter ve harita komutları, kutu çizimi, yazı hızı."""
import builtins
import contextlib
import io
import json
import os
import pathlib
import re
import tempfile
import time
import unittest
from unittest import mock

from test_oyun import ENTER, KOK, oynat

import gorsel
import main
import motor

HIKAYE = sorted((KOK / "hikaye").glob("bolum_*.json"))


def oyna(bolum, alt_bolum, girdiler):
    cikti, kalan = oynat(bolum, alt_bolum, girdiler)
    assert not kalan, kalan
    return re.sub("\x1b\\[[0-9;]*m", "", cikti)


class KomutTesti(unittest.TestCase):
    def test_ipucu_istenmeden_komut_gorunmez(self):
        self.assertNotIn("nmap -sS -f", oyna(1, 1, [ENTER, "merhaba"]))

    def test_ipucu_once_yonlendirir_sonra_komutu_verir(self):
        bir = oyna(1, 1, [ENTER, "ipucu"])
        self.assertIn("İpucu 1/2", bir)
        self.assertNotIn("nmap -sS -f", bir)
        iki = oyna(1, 1, [ENTER, "ipucu", " İPUCU ", "ipucu"])
        self.assertIn("nmap -sS -f 192.168.45.10", iki)
        self.assertNotIn("Geçersiz komut", iki)

    def test_buyuk_harfe_duyarli_istemde_de_calisir(self):
        self.assertIn("İpucu 1/2", oyna(2, 3, [ENTER, "IPUCU"]))

    def test_parola_isteminde_ipucu_parola_sayilir(self):
        cikti = oyna(1, 2, [ENTER, ENTER, "cat sabri_notlar.txt", ENTER, "ssh sabri@x", "ipucu"])
        self.assertIn("Hatalı parola", cikti)
        self.assertNotIn("İpucu 1/2", cikti)

    def test_envanter_toplananlari_gosterir(self):
        self.assertIn("Henüz ipucu toplanmadı", oyna(1, 1, [ENTER, "envanter"]))
        dolu = oyna(1, 2, [ENTER, ENTER, "envanter"])
        self.assertIn("─ ENVANTER", dolu)
        self.assertIn("• Paylaşım: 'Sabrinin_Sirlari' (SMB 445)", dolu)

    def test_harita(self):
        self.assertIn("AĞ HARİTASI", oyna(1, 1, [ENTER, "harita"]))

    def test_durum_paneli(self):
        cikti = oyna(1, 1, [])
        self.assertIn("HEDEF: 192.168.45.10", cikti)
        self.assertIn("ENVANTER: 0", cikti)
        self.assertIn("ipucu · envanter · harita", cikti)


def metinler(dugum):
    """İpucu ve koşullar dışındaki tüm metinler."""
    if isinstance(dugum, str):
        yield dugum
    elif isinstance(dugum, list):
        for oge in dugum:
            yield from metinler(oge)
    elif isinstance(dugum, dict):
        for anahtar, deger in dugum.items():
            if anahtar not in ("ipucu", "kosul"):
                yield from metinler(deger)


def istemler(dugum):
    """Parola dışındaki tüm komut istemleri."""
    if isinstance(dugum, list):
        for oge in dugum:
            yield from istemler(oge)
    elif isinstance(dugum, dict):
        if "sor" in dugum and not dugum.get("ham"):
            yield dugum
        for deger in dugum.values():
            yield from istemler(deger)


def alt_bolumler():
    for dosya in HIKAYE:
        for sira, adimlar in enumerate(json.loads(dosya.read_text(encoding="utf-8")), 1):
            yield f"{dosya.stem}.{sira}", adimlar


class HikayeTesti(unittest.TestCase):
    def test_her_alt_bolumde_panel_ve_harita_var(self):
        for ad, adimlar in alt_bolumler():
            with self.subTest(ad):
                self.assertTrue(any("panel" in a for a in adimlar))
                self.assertTrue(any("harita" in a for a in adimlar))

    def test_her_komut_isteminde_iki_ipucu_var(self):
        for ad, adimlar in alt_bolumler():
            for istem in istemler(adimlar):
                with self.subTest(ad, istem=istem["sor"]):
                    self.assertEqual(len(istem.get("ipucu", [])), 2)

    def test_cevap_ipucu_disinda_yazmaz(self):
        for ad, adimlar in alt_bolumler():
            for metin in metinler(adimlar):
                self.assertFalse(metin.lstrip().startswith("İpucu:") or "(İpucu:" in metin, (ad, metin))
                self.assertNotIn("Örn:", metin, ad)
            if ad == "bolum_3.3":  # son seçim bir menü; iki komut da görünür kalır
                continue
            ust = list(metinler([a for a in adimlar if "sor" not in a]))
            for istem in istemler(adimlar):
                cevap = istem.get("ipucu", ["", ""])[1]
                cevap = cevap if isinstance(cevap, str) else cevap["tr"]
                gorunen = ust + list(metinler([istem.get("once", []), istem["yanlis"]]))
                with self.subTest(ad, cevap=cevap):
                    self.assertTrue(cevap)
                    self.assertFalse([m for m in gorunen if cevap in m])


class GorselTesti(unittest.TestCase):
    def test_kutu_satirlari_ayni_genislikte(self):
        for kutu in (
            gorsel.kart("BAŞLIK", ["kısa", "uzun " * 40, ""]),
            gorsel.panel("BÖLÜM 1.1: KEŞİF VE OSINT", "192.168.45.10", "gizli", 3),
        ):
            satirlar = kutu.split("\n")
            self.assertEqual(len({len(s) for s in satirlar}), 1, kutu)
            self.assertLessEqual(len(satirlar[0]), 80)


class HizTesti(unittest.TestCase):
    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.ayar = pathlib.Path(klasor.name, "ayarlar.json")
        self.beklemeler = []
        for yama in (
            mock.patch.object(motor, "AYAR_DOSYASI", str(self.ayar)),
            mock.patch.object(motor, "SAVE_FILE", str(pathlib.Path(klasor.name, "kayit.json"))),
            mock.patch.object(motor, "hiz", "normal"),
            mock.patch.object(time, "sleep", self.beklemeler.append),
        ):
            yama.start()
            self.addCleanup(yama.stop)

    def test_hiz_sirayla_degisir_ve_saklanir(self):
        for beklenen, sure in (("normal", 2.0), ("hizli", 0.5), ("aninda", 0.0), ("normal", 2.0)):
            self.assertEqual(motor.hiz, beklenen)
            motor.bekle(2)
            self.assertEqual(self.beklemeler[-1], sure)
            motor.hiz_degistir()
        motor.hiz = "normal"
        motor.hiz_yukle()
        self.assertEqual(motor.hiz, "hizli")

    def test_bozuk_ayar_dosyasi_yok_sayilir(self):
        for icerik in ("bozuk", "[]", '{"hiz": ["x"]}', '{"hiz": "isik"}'):
            self.ayar.write_text(icerik)
            motor.hiz_yukle()
            self.assertEqual(motor.hiz, "normal", icerik)

    def test_menuden_hiz_degisir(self):
        with mock.patch.object(builtins, "input", mock.Mock(side_effect=["4", "3"])), \
                mock.patch.object(os, "system", lambda komut: 0), \
                contextlib.redirect_stdout(io.StringIO()), \
                self.assertRaises(SystemExit):
            main.ana_menu()
        self.assertEqual(motor.hiz, "hizli")


if __name__ == "__main__":
    unittest.main()
