# Dosya Yolu: main.py

from motor import ekran_temizle, yavas_yaz, kayit_yukle, yeni_oyun_baslat, enter_bekle, yukleme_cubugu
from motor import kaydet, envantere_ekle
from motor import YESIL, KIRMIZI, SARI, MAVI, BEYAZ, CYAN, MAGENTA, KALIN
import senaryo

import time
import sys

def bios_ekranini_goster():
    """Terminali gerçekçi bir BIOS/UEFI boot ekranına çevirir."""
    ekran_temizle()
    yavas_yaz("PhoenixBIOS 4.0 Release 6.1", BEYAZ, 0.005)
    yavas_yaz("Copyright 1985-2026 Phoenix Technologies Ltd.", BEYAZ, 0.005)
    print("")
    time.sleep(0.3)
    
    # Sisteminize özel donanım bilgileri
    yavas_yaz("CPU: AMD RYZEN 5 7535HS 3.3 GHz (Turbo 4.4GHz)", BEYAZ, 0.005)
    yavas_yaz("Memory Test: 16384 MB DDR5 OK", BEYAZ, 0.005)
    print("")
    time.sleep(0.3)
    yavas_yaz("GPU 1: RTX 2050 4GB GDDR6 - Initialized", BEYAZ, 0.005)
    yavas_yaz("GPU 2: AMD Radeon Graphics 512MB - Initialized", BEYAZ, 0.005)
    yavas_yaz("Storage 0: 512GB NVMe M.2 SSD - OK", BEYAZ, 0.005)
    print("")
    time.sleep(0.5)
    
    yukleme_cubugu("Network Stack Booting", 1.5)
    yukleme_cubugu("Decrypting Root File System", 1.2)
    yavas_yaz("\nLoading Bootloader...", SARI, 0.02)
    time.sleep(0.8)
    ekran_temizle()

def sur(oyun):
    """Motorun ürettiği işleri terminalde yapar; motorun dönüş değerini verir."""
    isler = {
        "yaz": yavas_yaz, "bas": print, "girdi": input, "enter": enter_bekle,
        "temizle": ekran_temizle, "cubuk": yukleme_cubugu, "bekle": time.sleep,
        "kaydet": kaydet, "envanter": envantere_ekle,
    }
    yanit = None
    while True:
        try:
            ad, *degerler = oyun.send(yanit)
        except StopIteration as bitis:
            return bitis.value
        yanit = isler[ad](*degerler)

def oyun_dongusu(baslangic_bolumu, baslangic_alt_bolumu):
    """Verilen [Bölüm, Alt_Bölüm] noktasından oyunu oynatır."""
    try:
        if sur(senaryo.oyna(baslangic_bolumu, baslangic_alt_bolumu)):
            yeni_oyun_baslat() # Kayıt silinir; yoksa "Devam Et" son seçimi yeniden oynatır
            ekran_temizle()
            yavas_yaz("\n=============================================", MAGENTA, 0.01)
            yavas_yaz(" VIGILANTE PROTOKOLÜ BAŞARIYLA TAMAMLANDI", MAGENTA, 0.01)
            yavas_yaz("=============================================", MAGENTA, 0.01)
            yavas_yaz("Ana menüye dönülüyor...", BEYAZ)
            time.sleep(3)
    except Exception as e:
        yavas_yaz(f"\n[!] KRİTİK ÇÖKME: {e}", KIRMIZI)
        yavas_yaz("[!] Sistem bağlantısı zorla kesildi. Ana menüye dönülüyor...", SARI)
        time.sleep(3)

def ana_menu():
    """Kullanıcı arayüzü ve giriş noktası."""
    while True:
        ekran_temizle()
        yavas_yaz("==================================================", CYAN, 0.005)
        yavas_yaz("       V I G I L A N T E  :  N E T W O R K        ", KALIN + CYAN, 0.005)
        yavas_yaz("==================================================", CYAN, 0.005)
        print("")
        
        kayit_verisi = kayit_yukle()
        mevcut_bolum = kayit_verisi.get('bolum', 1)
        mevcut_alt_bolum = kayit_verisi.get('alt_bolum', 1)
        
        print(f" {YESIL}[1]{BEYAZ} Yeni Operasyon Başlat")
        
        if mevcut_bolum > 1 or (mevcut_bolum == 1 and mevcut_alt_bolum > 1):
            print(f" {YESIL}[2]{BEYAZ} Operasyona Devam Et {CYAN}(Checkpoint: Bölüm {mevcut_bolum}.{mevcut_alt_bolum}){BEYAZ}")
            
        print(f" {YESIL}[3]{BEYAZ} Sistemden Çıkış")
        
        try:
            secim = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}")
        except (KeyboardInterrupt, EOFError):
            secim = "3"
        
        if secim == "1":
            yeni_oyun_baslat()
            ekran_temizle()
            oyun_dongusu(1, 1)
        elif secim == "2" and (mevcut_bolum > 1 or mevcut_alt_bolum > 1):
            ekran_temizle()
            oyun_dongusu(mevcut_bolum, mevcut_alt_bolum)
        elif secim == "3":
            yavas_yaz("\nBağlantı kesiliyor...", KIRMIZI)
            sys.exit(0)
        else:
            yavas_yaz("[-] Bilinmeyen komut.", KIRMIZI)
            time.sleep(0.5)

if __name__ == "__main__":
    bios_ekranini_goster()
    ana_menu()