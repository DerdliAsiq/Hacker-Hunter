# Dosya Yolu: motor.py

import sys
import time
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

def bekle(saniye):
    time.sleep(saniye * HIZLAR[hiz])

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
        yavas_yaz(f"[!] HATA: {AYAR_DOSYASI} yazılamadı.", KIRMIZI)

def terminali_hazirla():
    """Windows sistemlerde ANSI renk kodlarının çalışması için zorunlu hazırlık."""
    if os.name == 'nt':
        os.system('')

def ekran_temizle():
    """İşletim sistemine göre terminal ekranını temizler."""
    os.system('cls' if os.name == 'nt' else 'clear')

def yavas_yaz(metin, renk=BEYAZ, gecikme=0.02, yeni_satir=True):
    """Metni terminale hacker tarzında daktilo efektiyle yazar."""
    sys.stdout.write(renk)
    for harf in metin:
        sys.stdout.write(harf)
        sys.stdout.flush()
        bekle(gecikme)
    if yeni_satir:
        sys.stdout.write(BEYAZ + '\n')
    else:
        sys.stdout.write(BEYAZ)
    sys.stdout.flush()

def enter_bekle():
    """Uzun metinlerde ekran kirliliğini önlemek için kullanıcı onayı bekler."""
    input(f"{CYAN}\n[Devam etmek için ENTER'a bas]...{BEYAZ}")
    ekran_temizle()

def yukleme_cubugu(mesaj, saniye=2):
    """İşlem yapılıyormuş hissi veren sahte yükleme çubuğu animasyonu."""
    sys.stdout.write(f"{SARI}{mesaj} [")
    sys.stdout.flush()
    adim = saniye / 20.0
    for _ in range(20):
        sys.stdout.write("#")
        sys.stdout.flush()
        bekle(adim)
    sys.stdout.write(f"] TAMAMLANDI{BEYAZ}\n")
    sys.stdout.flush()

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
        yavas_yaz(f"[✔] CHECKPOINT YEDEKLENDİ (Bölüm: {bolum}.{alt_bolum})", CYAN, 0.01)
    except IOError:
        yavas_yaz(f"[!] HATA: {SAVE_FILE} dosyasına yazılamadı (I/O Hatası).", KIRMIZI)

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
                    yavas_yaz("[!] UYARI: Eski kayıt formatı tespit edildi. Sıfırlanıyor...", KIRMIZI)
                    return kayit_verisi_olustur()
                return veri
        except (json.JSONDecodeError, IOError):
            yavas_yaz("[!] UYARI: Kayıt dosyası bozuk. Veri sızıntısı koruması aktif. Sıfırlanıyor...", KIRMIZI)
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
        yavas_yaz(f"\n[+] ENVANTERE VERİ EKLENDİ: {oge}", MAGENTA)

# Modül yüklendiğinde Windows terminal ayarını otomatik yap
terminali_hazirla()