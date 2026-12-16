"""Ortak komutlar, motorun ekrana verdiği işler, yazı hızı ve hikaye kuralları."""
import json
import pathlib
import re
import tempfile
import unittest
from unittest import mock

from test_oyun import ENTER, KOK, oynat

import motor
import senaryo

HIKAYE = sorted((KOK / "hikaye").glob("bolum_*.json"))


def oyna(bolum, alt_bolum, girdiler):
    cikti, _, kalan = oynat(bolum, alt_bolum, girdiler)
    assert not kalan, kalan
    return re.sub("\x1b\\[[0-9;]*m", "", cikti)


def isler(bolum, alt_bolum, girdiler, ad):
    """Üretilen işlerden adı verilenlerin değerleri."""
    return [i[1:] for i in oynat(bolum, alt_bolum, girdiler)[1] if i[0] == ad]


PAROLA_YOLU = [ENTER, ENTER, "cat sabri_notlar.txt", ENTER, "ssh sabri@x"]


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
        cikti = oyna(1, 2, [*PAROLA_YOLU, "ipucu"])
        self.assertIn("Hatalı parola", cikti)
        self.assertNotIn("İpucu 1/2", cikti)

    def test_envanter_toplananlari_gosterir(self):
        self.assertIn("Henüz ipucu toplanmadı", oyna(1, 1, [ENTER, "envanter"]))
        dolu = oyna(1, 2, [ENTER, ENTER, "envanter"])
        self.assertIn("─ ENVANTER", dolu)
        self.assertIn("• Paylaşım: 'Sabrinin_Sirlari' (SMB 445)", dolu)

    def test_harita(self):
        self.assertIn("─ AĞ HARİTASI", oyna(1, 1, [ENTER, "harita"]))

    def test_bos_giris_yok_sayilir(self):
        cikti = oyna(1, 1, [ENTER, "", "   ", "ipucu"])
        self.assertNotIn("Geçersiz komut", cikti)
        self.assertEqual(cikti.count("Gerçek bir terminal komutu"), 2)  # istem ve ipucundan sonrası

    def test_parolada_bos_giris_yanlis_parola_sayilir(self):
        self.assertIn("Hatalı parola", oyna(1, 2, [*PAROLA_YOLU, ""]))


class IsTesti(unittest.TestCase):
    """Motor ekran çizmez; arayüzün yerleştireceği veriyi verir."""

    def test_panel_ve_harita_veri_olarak_gelir(self):
        (panel,), = isler(1, 1, [], "panel")
        self.assertEqual(panel, {"baslik": "BÖLÜM 1.1 · KEŞİF", "hedef": "192.168.45.10", "baglanti": "gizli"})
        (harita,), = isler(1, 1, [], "harita")
        self.assertIsInstance(harita, list)
        self.assertIn("192.168.45.10", "".join(harita))

    def test_envanter_listesi_basta_ve_her_eklemede_gelir(self):
        listeler = [ogeler for ogeler, in isler(1, 2, [ENTER, ENTER], "envanter")]
        self.assertEqual(listeler, [[], ["Paylaşım: 'Sabrinin_Sirlari' (SMB 445)"]])

    def test_parola_istemi_gizli_isaretli_ve_parcasiz(self):
        istemler_ = isler(1, 2, PAROLA_YOLU, "girdi")
        self.assertEqual([ham for _, _, ham in istemler_], [False, False, True])
        self.assertEqual(istemler_[-1][1], [])


def metinler(dugum):
    """İpucu, koşul ve komut parçaları dışındaki tüm metinler."""
    if isinstance(dugum, str):
        yield dugum
    elif isinstance(dugum, list):
        for oge in dugum:
            yield from metinler(oge)
    elif isinstance(dugum, dict):
        for anahtar, deger in dugum.items():
            if anahtar not in ("ipucu", "kosul", "parcalar"):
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


def cevaplar(ad, istem):
    """İstemin ikinci ipucundaki komut(lar)."""
    cevap = istem["ipucu"][1]
    cevap = cevap if isinstance(cevap, str) else cevap["tr"]
    if ad != "bolum_3.3":
        return [cevap]
    return ["./extract_zeroday.sh", "shred -uz /var/www/hidden_db/* && rm -rf / --no-preserve-root"]


def kurulabilir(cevap, parcalar):
    """Cevap, parçalar aralarında boşlukla yan yana dizilerek yazılabiliyor mu?"""
    return any(cevap == p or (cevap.startswith(p + " ") and kurulabilir(cevap[len(p) + 1:], parcalar))
               for p in parcalar)


def tum_alanlar(dugum, anahtar):
    if isinstance(dugum, list):
        for oge in dugum:
            yield from tum_alanlar(oge, anahtar)
    elif isinstance(dugum, dict):
        if anahtar in dugum:
            yield dugum
        for deger in dugum.values():
            yield from tum_alanlar(deger, anahtar)


class ParcaTesti(unittest.TestCase):
    def test_her_istemde_cevap_parcalardan_kurulur(self):
        for ad, adimlar in alt_bolumler():
            for istem in istemler(adimlar):
                for cevap in cevaplar(ad, istem):
                    with self.subTest(ad, cevap=cevap):
                        self.assertTrue(kurulabilir(cevap, istem.get("parcalar", [])))

    def test_parcalar_cevabi_ele_vermez(self):
        for ad, adimlar in alt_bolumler():
            if ad == "bolum_3.3":  # bulmaca değil, seçim
                continue
            for istem in istemler(adimlar):
                cevap, = cevaplar(ad, istem)
                parcalar = istem.get("parcalar", [])
                with self.subTest(ad, cevap=cevap):
                    self.assertGreaterEqual(len([p for p in parcalar if p not in cevap]), 2, "yanlış parça az")
                    self.assertFalse(" ".join(parcalar).startswith(cevap), "parçalar cevap sırasında")

    def test_parcalarla_kurulan_cevap_kabul_edilir(self):
        for ad, adimlar in alt_bolumler():
            for istem in istemler(adimlar):
                for cevap in cevaplar(ad, istem):
                    komut = cevap if istem.get("buyuk_kucuk") else cevap.lower()
                    secenek = next((s for s in istem["secenekler"] if senaryo.uyuyor(s["kosul"], komut)), None)
                    with self.subTest(ad, cevap=cevap):
                        self.assertIsNotNone(secenek)
                        self.assertFalse([a for a in secenek.get("adimlar", []) if "tekrar" in a or "basarisiz" in a])


class SigmaTesti(unittest.TestCase):
    """80 sütunluk pencerede yan panel 30, günlük 42 karakter alır."""

    def test_haritalar_yan_panele_sigar(self):
        for ad, adimlar in alt_bolumler():
            for adim in tum_alanlar(adimlar, "harita"):
                for satir in senaryo.metin(adim["harita"]).split("\n"):
                    with self.subTest(ad, satir=satir):
                        self.assertLessEqual(len(satir), 30)

    def test_cizim_ve_tablolar_gunluge_sigar(self):
        for ad, adimlar in alt_bolumler():
            for anahtar in ("yaz", "bas"):
                for adim in tum_alanlar(adimlar, anahtar):
                    for satir in re.sub(r"\{[A-Z]+\}", "", senaryo.metin(adim[anahtar])).split("\n"):
                        if "   " in satir.strip():  # hizalanmış satır: kayarsa bozulur
                            with self.subTest(ad, satir=satir):
                                self.assertLessEqual(len(satir), 42)


class HizTesti(unittest.TestCase):
    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.ayar = pathlib.Path(klasor.name, "ayarlar.json")
        for yama in (
            mock.patch.object(motor, "AYAR_DOSYASI", str(self.ayar)),
            mock.patch.object(motor, "hiz", "normal"),
            mock.patch.object(motor, "bildirimler", []),
        ):
            yama.start()
            self.addCleanup(yama.stop)

    def test_hiz_sirayla_degisir_ve_saklanir(self):
        for beklenen, sure in (("normal", 2.0), ("hizli", 0.5), ("aninda", 0.0), ("normal", 2.0)):
            self.assertEqual(motor.hiz, beklenen)
            self.assertEqual(motor.sure(2), sure)
            motor.hiz_degistir()
        motor.hiz = "normal"
        motor.hiz_yukle()
        self.assertEqual(motor.hiz, "hizli")

    def test_bozuk_ayar_dosyasi_yok_sayilir(self):
        for icerik in ("bozuk", "[]", '{"hiz": ["x"]}', '{"hiz": "isik"}'):
            self.ayar.write_text(icerik)
            motor.hiz_yukle()
            self.assertEqual(motor.hiz, "normal", icerik)


if __name__ == "__main__":
    unittest.main()
