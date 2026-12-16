"""Tam ekran arayüz: tıklama, yazma, yan paneller. Textual gerekir (.venv/bin/python ile çalıştır)."""
import asyncio
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

import motor

try:
    from textual.widgets import Button

    import ekran
except ModuleNotFoundError as hata:
    if hata.name.split(".")[0] not in ("textual", "rich"):
        raise
    ekran = None


@unittest.skipIf(ekran is None, "Textual kurulu değil")
class EkranTesti(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        klasor = tempfile.TemporaryDirectory()
        self.addCleanup(klasor.cleanup)
        self.kayit = pathlib.Path(klasor.name, "save_data.json")
        for yama in (
            mock.patch.object(motor, "SAVE_FILE", str(self.kayit)),
            mock.patch.object(motor, "AYAR_DOSYASI", str(pathlib.Path(klasor.name, "ayarlar.json"))),
            mock.patch.object(motor, "hiz", "aninda"),
            mock.patch.object(motor, "bildirimler", []),
        ):
            yama.start()
            self.addCleanup(yama.stop)

    def kaydet(self, bolum, alt_bolum):
        self.kayit.write_text(json.dumps({"bolum": bolum, "alt_bolum": alt_bolum, "envanter": []}))

    async def bekle_kadar(self, pilot, kosul):
        for _ in range(300):
            if kosul():
                await pilot.pause()
                return
            await asyncio.sleep(0.01)
        self.fail("beklenen duruma gelinmedi")

    def ana(self, secici):
        return self.app.screen_stack[0].query_one(secici)

    def gunluk(self):
        return "\n".join(str(s.content) for s in self.app.screen_stack[0].query("#gunluk Static"))

    def parcalar(self):
        return {str(d.label): d for d in self.app.screen_stack[0].query(".parca").results(Button)}

    async def menuden(self, pilot, dugme):
        await self.bekle_kadar(pilot, lambda: isinstance(self.app.screen, ekran.Menu))
        await pilot.click(f"#{dugme}")

    async def durum(self, pilot, tur):
        await self.bekle_kadar(pilot, lambda: self.app.bekliyor == tur)

    async def devam(self, pilot):
        await self.durum(pilot, "enter")
        await pilot.press("enter")

    async def yaz(self, pilot, komut):
        await self.durum(pilot, "girdi")
        self.ana("#komut").value = komut
        await pilot.press("enter")

    def calistir(self, boyut=(100, 30)):
        self.app = ekran.VigilanteApp()
        return self.app.run_test(size=boyut)

    async def test_klavyeyle_oynanir_ve_checkpoint_yazilir(self):
        async with self.calistir() as pilot:
            await self.menuden(pilot, "yeni")
            await self.devam(pilot)
            await self.durum(pilot, "girdi")
            await pilot.press(*"nmap", "space", *"-sS", "space", *"192.168.45.10", "enter")
            await self.devam(pilot)
            await self.bekle_kadar(pilot, self.kayit.exists)
            self.assertEqual(json.loads(self.kayit.read_text())["alt_bolum"], 2)

    async def test_parcaya_tiklayinca_komut_kurulur(self):
        async with self.calistir() as pilot:
            await self.menuden(pilot, "yeni")
            await self.devam(pilot)
            await self.durum(pilot, "girdi")
            for parca in ("nmap", "-sS", "192.168.45.10"):
                await pilot.click(self.parcalar()[parca])
            self.assertEqual(self.ana("#komut").value, "nmap -sS 192.168.45.10")
            self.assertTrue(self.ana("#komut").has_focus)
            await pilot.click("#gonder")
            await self.durum(pilot, "enter")
            self.assertIn("Sessiz tarama başarıyla tamamlandı", self.gunluk())

    async def test_sil_dugmesi_satiri_temizler(self):
        async with self.calistir() as pilot:
            await self.menuden(pilot, "yeni")
            await self.devam(pilot)
            await self.durum(pilot, "girdi")
            self.ana("#komut").value = "yanlis"
            await pilot.click("#sil")
            self.assertEqual(self.ana("#komut").value, "")

    async def test_ipucu_dugmesi_yazilani_silmez(self):
        async with self.calistir() as pilot:
            await self.menuden(pilot, "yeni")
            await self.devam(pilot)
            await self.durum(pilot, "girdi")
            self.ana("#komut").value = "nm"
            await pilot.click("#ipucu")
            await self.bekle_kadar(pilot, lambda: "İpucu 1/2" in self.gunluk())
            self.assertEqual(self.ana("#komut").value, "nm")

    async def test_bos_enter_yok_sayilir(self):
        async with self.calistir() as pilot:
            await self.menuden(pilot, "yeni")
            await self.devam(pilot)
            await self.yaz(pilot, "")
            await self.durum(pilot, "girdi")
            self.assertNotIn("Geçersiz komut", self.gunluk())

    async def test_parola_isteminde_parca_ve_ipucu_yok(self):
        self.kaydet(1, 2)
        async with self.calistir() as pilot:
            await self.menuden(pilot, "devam")
            await self.devam(pilot)
            await self.devam(pilot)
            await self.yaz(pilot, "cat sabri_notlar.txt")
            await self.devam(pilot)
            await self.yaz(pilot, "ssh sabri@192.168.45.10")
            await self.bekle_kadar(pilot, lambda: self.app.bekliyor == "girdi" and self.ana("#ipucu").disabled)
            self.assertEqual(self.parcalar(), {})

    async def test_yan_paneller_ve_durum_satiri(self):
        self.kaydet(1, 2)
        async with self.calistir() as pilot:
            await self.menuden(pilot, "devam")
            await self.devam(pilot)
            self.assertIn("192.168.45.10", str(self.ana("#durum").content))
            self.assertIn("22/tcp", str(self.ana("#harita").content))
            await self.devam(pilot)
            await self.durum(pilot, "girdi")
            self.assertIn("Sabrinin_Sirlari", str(self.ana("#envanter").content))
            await pilot.click("#harita")
            await self.bekle_kadar(pilot, lambda: isinstance(self.app.screen, ekran.Buyutec))
            await pilot.press("escape")
            await self.bekle_kadar(pilot, lambda: not isinstance(self.app.screen, ekran.Buyutec))

    async def test_menu_dugmesi_menuye_doner(self):
        async with self.calistir() as pilot:
            await self.menuden(pilot, "yeni")
            await self.durum(pilot, "enter")
            await pilot.click("#menu")
            await self.menuden(pilot, "yeni")
            await self.devam(pilot)
            await self.durum(pilot, "girdi")

    async def test_oyun_sonu_kaydi_siler_ve_menuye_doner(self):
        self.kaydet(3, 3)
        async with self.calistir() as pilot:
            await self.menuden(pilot, "devam")
            await self.devam(pilot)
            await self.yaz(pilot, "shred x && rm -rf / --no-preserve-root")
            await self.devam(pilot)
            await self.devam(pilot)
            await self.bekle_kadar(pilot, lambda: isinstance(self.app.screen, ekran.Menu))
            self.assertFalse(self.kayit.exists())
            self.assertFalse(self.app.screen.query("#devam"))

    async def test_menu_en_kucuk_pencereye_sigar(self):
        self.kaydet(2, 1)
        async with self.calistir(boyut=(80, 24)) as pilot:
            await self.bekle_kadar(pilot, lambda: isinstance(self.app.screen, ekran.Menu))
            dugmeler = list(self.app.screen.query(Button))
            self.assertEqual(len(dugmeler), 4)
            for dugme in dugmeler:
                gorunen = self.app.screen.find_widget(dugme).visible_region
                self.assertEqual(gorunen.height, dugme.outer_size.height, str(dugme.label))
                self.assertGreater(gorunen.height, 0, str(dugme.label))

    async def test_menuden_hiz_degisir(self):
        async with self.calistir() as pilot:
            await self.menuden(pilot, "hiz")
            self.assertEqual(motor.hiz, "normal")

    async def test_hata_menuye_dondurur(self):
        with mock.patch.object(ekran.oturum, "oyna", side_effect=RuntimeError("bozuk bölüm")):
            async with self.calistir() as pilot:
                await self.menuden(pilot, "yeni")
                await self.durum(pilot, "enter")
                self.assertIn("bozuk bölüm", self.gunluk())
                await pilot.press("enter")
                await self.bekle_kadar(pilot, lambda: isinstance(self.app.screen, ekran.Menu))

    async def test_kucuk_pencerede_uyari(self):
        async with self.calistir(boyut=(60, 20)) as pilot:
            await pilot.pause()
            self.assertTrue(self.app.screen_stack[0].has_class("kucuk"))
            await pilot.resize_terminal(100, 30)
            await pilot.pause()
            self.assertFalse(self.app.screen_stack[0].has_class("kucuk"))


if __name__ == "__main__":
    unittest.main()
