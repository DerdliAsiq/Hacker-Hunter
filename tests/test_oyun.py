"""Oyunun yolunu (checkpoint, envanter, son kayıt) ekran olmadan oynatıp 'altın' dosyalarla karşılaştırır.

Oyun mantığını bilerek değiştirdiysen: IZ_YAZ=1 python3 -m unittest discover -s tests, sonra diff'i incele.
"""
import os
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

KOK = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KOK))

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


def yazi(is_):
    """Bir ekran işinin oyuncuya gösterdiği metin."""
    ad, *degerler = is_
    if ad in ("yaz", "bas", "cubuk", "girdi"):
        return degerler[0]
    if ad == "kart":
        return f"─ {degerler[0]}\n" + "\n".join(degerler[1])
    if ad == "harita":
        return "<harita>\n" + "\n".join(degerler[0])
    if ad == "panel":
        p = degerler[0]
        return f"{p['baslik']}\nHEDEF: {p['hedef']}\nBAĞLANTI: {p['baglanti']}"
    return ""


def oynat(bolum, alt_bolum, girdiler):
    """Oyunu oynatır. (metin + son kayıt, işler, tüketilmeyen girdiler) döndürür."""
    girdiler = list(girdiler)
    isler = []
    with tempfile.TemporaryDirectory() as klasor:
        kayit = pathlib.Path(klasor, "save_data.json")
        with mock.patch.object(motor, "SAVE_FILE", str(kayit)), \
                mock.patch.object(motor, "bildirimler", []):
            oyun = oturum.oyna(bolum, alt_bolum)
            yanit = None
            while True:
                try:
                    is_ = oyun.send(yanit)
                except StopIteration:
                    break
                isler.append(is_)
                yanit = None
                if is_[0] in ("girdi", "enter"):
                    if not girdiler:
                        break
                    girdi = girdiler.pop(0)
                    if is_[0] == "girdi":
                        yanit = girdi
        son_kayit = kayit.read_text() if kayit.exists() else "yok"
    metin = "\n".join(yazi(i) for i in isler)
    return f"{metin}\n--- kayit: {son_kayit}\n", isler, girdiler


def iz(cikti):
    """Oyunun yolu: kaydedilen noktalar, toplanan ipuçları, son kayıt. Görünümden bağımsız."""
    duz = re.sub("\x1b\\[[0-9;]*m", "", cikti)
    olaylar = re.findall(r"CHECKPOINT YEDEKLENDİ \(Bölüm: [^)]*\)|ENVANTERE VERİ EKLENDİ: .*|^--- kayit: .*", duz, re.M)
    return "\n".join(olaylar) + "\n"


class IzTesti(unittest.TestCase):
    maxDiff = 4000

    def test_senaryolar(self):
        for ad, senaryo in SENARYOLAR.items():
            with self.subTest(ad):
                cikti, _, kalan = oynat(*senaryo)
                self.assertEqual(kalan, [], "senaryo tüm girdileri tüketmedi")
                yol = ALTIN / f"{ad}.iz"
                if os.environ.get("IZ_YAZ"):
                    yol.write_text(iz(cikti), encoding="utf-8")
                self.assertEqual(iz(cikti), yol.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
