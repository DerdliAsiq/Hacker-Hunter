"""Sahne motoru: hikaye/*.json dosyalarını yorumlar.

Motor ekrana yazmaz, girdi okumaz, beklemez. oyna() yapılacak işleri
(ad, *değerler) olarak üretir; 'girdi' işine cevap send() ile geri verilir.
Böylece aynı motor hem terminalden hem tarayıcıdan sürülebilir.
"""
import json
import os

from motor import YESIL, KIRMIZI, SARI, MAVI, BEYAZ, CYAN, MAGENTA, KALIN

RENKLER = {
    "YESIL": YESIL, "KIRMIZI": KIRMIZI, "SARI": SARI, "MAVI": MAVI,
    "BEYAZ": BEYAZ, "CYAN": CYAN, "MAGENTA": MAGENTA, "KALIN": KALIN,
}
HIKAYE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hikaye")
DIL = "tr"

SON = 99
TEKRAR = "tekrar"        # içinde bulunulan komut istemine geri dön
BASARISIZ = "basarisiz"  # alt bölümü baştan oynat


def bolum_dosyasi(bolum):
    return os.path.join(HIKAYE, f"bolum_{bolum}.json")


def metin(m):
    """Dile bağlı olmayan metin düz string, diğerleri {"tr": ...} olarak yazılır."""
    return m if isinstance(m, str) else m[DIL]


def renkli(ad):
    """'MAGENTA+KALIN' -> ANSI kodları."""
    return "".join(RENKLER[parca] for parca in ad.split("+"))


def boya(satir):
    """Satır içindeki {KIRMIZI} gibi yer tutucuları ANSI koduna çevirir."""
    for ad, kod in RENKLER.items():
        satir = satir.replace("{" + ad + "}", kod)
    return satir


def uyuyor(kosul, komut):
    if isinstance(kosul, str):
        return kosul in komut
    if "hepsi" in kosul:
        return all(uyuyor(k, komut) for k in kosul["hepsi"])
    if "biri" in kosul:
        return any(uyuyor(k, komut) for k in kosul["biri"])
    if "tam" in kosul:
        return komut == kosul["tam"]
    return len(komut.split()) >= kosul["kelime"]


def komut_istemi(adim):
    istem = metin(adim["sor"]) if adim.get("duz") else f"{SARI}\n{adim['sor']} {BEYAZ}"
    while True:
        yield from calistir(adim.get("once", []))
        komut = yield "girdi", istem
        if not adim.get("ham"):
            komut = komut.strip()
            if not adim.get("buyuk_kucuk"):
                komut = komut.lower()

        secenek = next((s for s in adim["secenekler"] if uyuyor(s["kosul"], komut)), None)
        sonuc = yield from calistir(secenek.get("adimlar", []) if secenek else adim["yanlis"])
        if secenek is None:
            if adim.get("tek_sefer"):
                return TEKRAR
        elif sonuc != TEKRAR:
            return sonuc


def calistir(adimlar):
    """Adımları sırayla işler; TEKRAR veya BASARISIZ görürse onu döndürür."""
    for adim in adimlar:
        if "yaz" in adim:
            yield "yaz", metin(adim["yaz"]), renkli(adim.get("renk", "BEYAZ"))
        elif "bas" in adim:
            yield "bas", boya(metin(adim["bas"]))
        elif "sor" in adim:
            sonuc = yield from komut_istemi(adim)
            if sonuc:
                return sonuc
        elif "enter" in adim:
            yield ("enter",)
        elif "temizle" in adim:
            yield ("temizle",)
        elif "cubuk" in adim:
            yield "cubuk", metin(adim["cubuk"]), adim["sn"]
        elif "bekle" in adim:
            yield "bekle", adim["bekle"]
        elif "envanter" in adim:
            yield "envanter", metin(adim["envanter"])
        elif "kaydet" in adim:
            yield ("kaydet", *adim["kaydet"])
        elif TEKRAR in adim:
            return TEKRAR
        elif BASARISIZ in adim:
            return BASARISIZ
        else:
            raise ValueError(f"Bilinmeyen adım: {adim}")


def oyna(bolum, alt_bolum):
    """Verilen noktadan oyunu oynatır. Oyun sonuna ulaşılırsa True döndürür."""
    while bolum != SON:
        if not os.path.exists(bolum_dosyasi(bolum)):
            yield "yaz", f"[!] HATA: Kritik State Machine çökmesi. Geçersiz bölüm kodu: {bolum}", KIRMIZI
            return False
        with open(bolum_dosyasi(bolum), encoding="utf-8") as dosya:
            alt_bolumler = json.load(dosya)
        if not 1 <= alt_bolum <= len(alt_bolumler):
            alt_bolum = 1

        if (yield from calistir(alt_bolumler[alt_bolum - 1])) == BASARISIZ:
            continue
        if alt_bolum < len(alt_bolumler):
            alt_bolum += 1
        else:
            bolum, alt_bolum = bolum + 1, 1
            if not os.path.exists(bolum_dosyasi(bolum)):
                bolum = SON
    return True
