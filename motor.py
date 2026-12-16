# Dosya Yolu: motor.py
"""Renkler, yazı hızı, kayıt ve envanter. Ekrana yazmaz; mesajlarını bildirimler listesine bırakır."""

import os
import json

# Terminal ANSI Renk Kodları (Gelişmiş Palet)
BEYAZ = '\033[0m'
KALIN = '\033[1m'
YESIL = '\033[92m'
KIRMIZI = '\033[91m'
SARI = '\033[93m'
MAVI = '\033[94m'
CYAN = '\033[96m'
MAGENTA = '\033[95m'

SAVE_FILE = 'save_data.json'
AYAR_DOSYASI = 'ayarlar.json'  # kayıttan ayrı: yeni oyun ve oyun sonu kaydı siler

# Yazı hızı: beklemelerin çarpanı
HIZLAR = {'normal': 1.0, 'hizli': 0.25, 'aninda': 0.0}
hiz = 'normal'

# Arayüzün göstereceği (metin, renk) mesajları
bildirimler = []

def bildir(metin, renk=BEYAZ):
    bildirimler.append((metin, renk))

def bildirimleri_al():
    """Biriken mesajları verir ve listeyi boşaltır."""
    alinan = bildirimler[:]
    bildirimler.clear()
    return alinan

def sure(saniye):
    """Seçili yazı hızına göre beklenecek süre."""
    return saniye * HIZLAR[hiz]

def hiz_yukle():
    global hiz
    try:
        with open(AYAR_DOSYASI) as dosya:
            secilen = json.load(dosya)['hiz']
    except (OSError, ValueError, KeyError, TypeError):
        return
    if secilen in list(HIZLAR):
        hiz = secilen

def hiz_degistir():
    global hiz
    sira = list(HIZLAR)
    hiz = sira[(sira.index(hiz) + 1) % len(sira)]
    try:
        with open(AYAR_DOSYASI, 'w') as dosya:
            json.dump({'hiz': hiz}, dosya)
    except OSError:
        bildir(f"[!] HATA: {AYAR_DOSYASI} yazılamadı.", KIRMIZI)

# --- VERİTABANI (JSON I/O) VE KAYIT SİSTEMİ ---

def kayit_verisi_olustur():
    """Sıfırıncı noktadan (Yeni Oyun) veritabanı şemasını oluşturur."""
    return {'bolum': 1, 'alt_bolum': 1, 'envanter': []}

def kaydet(bolum, alt_bolum, envanter=None):
    """
    Oyuncunun ilerlemesini ve alt bölüm checkpoint'lerini kaydeder.
    JSON bozulmalarına karşı I/O koruması içerir.
    """
    if envanter is None:
        mevcut = kayit_yukle()
        envanter = mevcut.get('envanter', [])

    veri = {'bolum': bolum, 'alt_bolum': alt_bolum, 'envanter': envanter}
    try:
        with open(SAVE_FILE, 'w') as dosya:
            json.dump(veri, dosya)
        bildir(f"[✔] CHECKPOINT YEDEKLENDİ (Bölüm: {bolum}.{alt_bolum})", CYAN)
    except IOError:
        bildir(f"[!] HATA: {SAVE_FILE} dosyasına yazılamadı (I/O Hatası).", KIRMIZI)

def kayit_yukle():
    """
    Kayıt dosyasını güvenli bir şekilde okur.
    Eski sürüm şema tespit edilirse veya dosya bozuksa sıfırlar.
    """
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r') as dosya:
                veri = json.load(dosya)
                # Şema Uyumluluk Kontrolü (Backward Compatibility)
                if 'bolum' not in veri or 'alt_bolum' not in veri or 'envanter' not in veri:
                    bildir("[!] UYARI: Eski kayıt formatı tespit edildi. Sıfırlanıyor...", KIRMIZI)
                    return kayit_verisi_olustur()
                return veri
        except (json.JSONDecodeError, IOError):
            bildir("[!] UYARI: Kayıt dosyası bozuk. Veri sızıntısı koruması aktif. Sıfırlanıyor...", KIRMIZI)
            return kayit_verisi_olustur()
    return kayit_verisi_olustur()

def yeni_oyun_baslat():
    """Mevcut kayıt dosyasını güvenli bir şekilde siler."""
    try:
        if os.path.exists(SAVE_FILE):
            os.remove(SAVE_FILE)
    except OSError:
        pass

# --- ENVANTER YÖNETİMİ ---

def envantere_ekle(oge):
    """Bulunan ipuçlarını veya verileri listeye ekler ve anında kaydeder."""
    veri = kayit_yukle()
    if oge not in veri['envanter']:
        veri['envanter'].append(oge)
        kaydet(veri['bolum'], veri['alt_bolum'], veri['envanter'])
        bildir(f"\n[+] ENVANTERE VERİ EKLENDİ: {oge}", MAGENTA)
