"""Oyunun ekran çıktısını, son kaydını ve bekleme süresini 'altın' dosyalarla karşılaştırır.

Metni bilerek değiştirdiysen: ALTIN_YAZ=1 python3 -m unittest discover -s tests, sonra diff'i incele.
"""
import builtins
import contextlib
import io
import os
import pathlib
import re
import sys
import tempfile
import time
import unittest
from unittest import mock

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

import main
import motor
import oturum

ALTIN = pathlib.Path(__file__).parent / "altin"

ENTER = ""

# Her alt bölüm: her istemde önce yanlış, sonra doğru girdiler.
TAM_OYUN = [
    # 1.1
    ENTER, "merhaba", "nmap 10.0.0.1", "nmap192.168.45.10", "nmap -A -T4 192.168.45.10",
    "  NMAP -sS -f 192.168.45.10  ", ENTER,
    # 1.2
    ENTER, ENTER, "xyz", "ls", "cat SABRI_NOTLAR.txt", ENTER,
    "ssh root@192.168.45.10", "ssh sabri@192.168.45.10", " 123456",
    "SSH Sabri@192.168.45.10", "123456", ENTER,
    # 1.3 (gcc bölümü baştan başlatır)
    ENTER, "whoami", "gcc exploit.c",
    ENTER, "sudo -l", "ls", "sudo -i", "ls", "scp /root/sentinus_master_dump.sql .",
    "ls", "history -c", ENTER,
    # 2.1
    ENTER, "x", "airmon-ng start wlan0", "x", "airodump-ng wlan0mon", ENTER,
    # 2.2
    ENTER, "x", "aireplay-ng --deauth 0 -a 00:11:22:33:44:55 wlan0mon", ENTER,
    # 2.3 (büyük/küçük harfe duyarlı)
    ENTER, "ECHO uyari.txt", "echo hi > uyari.txt", "SCP uyari.txt",
    "scp uyari.txt kurban@192.168.1.45:/Desktop/", ENTER, ENTER,
    # 3.1
    ENTER, "x", "proxychains service tor start", "x", "gpg --decrypt gizemli_mesaj.asc",
    ENTER, "x", "proxychains ssh -i rsa_key anon@bratva_c2_node_99.onion",
    # 3.2
    ENTER, ENTER, "x", "find / -name '*.db'", ENTER,
    # 3.3
    ENTER, "x", "./extract_zeroday.sh", ENTER,
]

SENARYOLAR = {
    "tam_oyun_karanlik": (1, 1, TAM_OYUN),
    # Son seçimden önce girdi biter: kayıtta tüm envanter görünür.
    "son_secimden_once": (1, 1, TAM_OYUN[:-3]),
    "final_vigilante": (3, 3, [ENTER, "shred x && rm -rf / --no-preserve-root", ENTER]),
    "gecersiz_alt_bolum": (2, 9, [ENTER]),
    "gecersiz_bolum": (7, 1, []),
}


def oynat(bolum, alt_bolum, girdiler):
    girdiler = list(girdiler)
    cikti = io.StringIO()
    beklemeler = []

    def sahte_input(istem=""):
        print(istem, end="")
        if not girdiler:
            raise EOFError("girdi bitti")
        girdi = girdiler.pop(0)
        print(girdi)
        return girdi

    with tempfile.TemporaryDirectory() as klasor:
        kayit = pathlib.Path(klasor, "save_data.json")
        with mock.patch.object(motor, "SAVE_FILE", str(kayit)), \
                mock.patch.object(builtins, "input", sahte_input), \
                mock.patch.object(time, "sleep", beklemeler.append), \
                mock.patch.object(os, "system", lambda komut: print("<TEMIZLE>")), \
                contextlib.redirect_stdout(cikti):
            main.oyun_dongusu(bolum, alt_bolum)
        son_kayit = kayit.read_text() if kayit.exists() else "yok"

    # Geçici klasörün yolu her çalıştırmada değişir.
    metin = cikti.getvalue().replace(str(kayit), "<KAYIT>")
    ozet = f"\n--- kayit: {son_kayit}\n--- bekleme: {sum(beklemeler):.3f}\n"
    return metin + ozet, girdiler


def iz(cikti):
    """Oyunun yolu: kaydedilen noktalar, toplanan ipuçları, son kayıt. Görünümden bağımsız."""
    duz = re.sub("\x1b\\[[0-9;]*m", "", cikti)
    olaylar = re.findall(r"CHECKPOINT YEDEKLENDİ \(Bölüm: [^)]*\)|ENVANTERE VERİ EKLENDİ: .*|^--- kayit: .*", duz, re.M)
    return "\n".join(olaylar) + "\n"


def surucu(bolum, alt_bolum, girdiler):
    """Oyunu ekran olmadan oynatır; yalnız kayıt tarafının yazdıklarını toplar."""
    girdiler = list(girdiler)
    cikti = io.StringIO()
    with tempfile.TemporaryDirectory() as klasor:
        kayit = pathlib.Path(klasor, "save_data.json")
        with mock.patch.object(motor, "SAVE_FILE", str(kayit)), \
                mock.patch.object(time, "sleep", lambda saniye: None), \
                contextlib.redirect_stdout(cikti):
            oyun = oturum.oyna(bolum, alt_bolum)
            yanit = None
            while True:
                try:
                    ad, *_ = oyun.send(yanit)
                except StopIteration:
                    break
                yanit = None
                if ad in ("girdi", "enter"):
                    if not girdiler:
                        break
                    girdi = girdiler.pop(0)
                    if ad == "girdi":
                        yanit = girdi
        son_kayit = kayit.read_text() if kayit.exists() else "yok"
    return cikti.getvalue() + f"\n--- kayit: {son_kayit}\n", girdiler


class IzTesti(unittest.TestCase):
    maxDiff = 4000

    def test_oyun_yolu_ekrandan_bagimsiz(self):
        for ad, senaryo in SENARYOLAR.items():
            with self.subTest(ad):
                cikti, kalan = surucu(*senaryo)
                self.assertEqual(kalan, [], "senaryo tüm girdileri tüketmedi")
                self.assertEqual(iz(cikti), (ALTIN / f"{ad}.iz").read_text(encoding="utf-8"))


class AltinTesti(unittest.TestCase):
    maxDiff = 4000

    def test_senaryolar(self):
        for ad, senaryo in SENARYOLAR.items():
            with self.subTest(ad):
                cikti, kalan = oynat(*senaryo)
                self.assertEqual(kalan, [], "senaryo tüm girdileri tüketmedi")
                dosya = ALTIN / f"{ad}.txt"
                if os.environ.get("ALTIN_YAZ"):
                    ALTIN.mkdir(exist_ok=True)
                    dosya.write_text(cikti, encoding="utf-8")
                # .iz dosyası yalnız oyun mantığı bilerek değişince yenilenir.
                yol = ALTIN / f"{ad}.iz"
                if os.environ.get("IZ_YAZ"):
                    yol.write_text(iz(cikti), encoding="utf-8")
                self.assertEqual(iz(cikti), yol.read_text(encoding="utf-8"))
                self.assertEqual(cikti, dosya.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
