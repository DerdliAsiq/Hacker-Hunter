# Dosya Yolu: assets/bolum_2.py

from motor import yavas_yaz, kaydet, envantere_ekle, enter_bekle, yukleme_cubugu, ekran_temizle
from motor import YESIL, KIRMIZI, SARI, MAVI, BEYAZ, CYAN, MAGENTA, KALIN
import time

def baslat(alt_bolum):
    """
    Bölüm 2: Operasyon Kafe (Defansif Siber Harekat).
    Checkpoint mekanizması (alt_bolum) ile kaldığı yerden devam eder.
    """
    if alt_bolum == 1:
        sonuc = alt_bolum_2_1()
        if sonuc:
            alt_bolum = 2
        else:
            return 2, 1 # Hata durumunda aynı alt bölüme dön

    if alt_bolum == 2:
        sonuc = alt_bolum_2_2()
        if sonuc:
            alt_bolum = 3
        else:
            return 2, 2

    if alt_bolum == 3:
        sonuc = alt_bolum_2_3()
        if sonuc:
            # Bölüm 2 bitti, Bölüm 3'e (Yeraltı) geçiş sinyali (3, 1)
            return 3, 1
        else:
            return 2, 3

    return 2, 1

def alt_bolum_2_1():
    """Alt Bölüm 2.1: Havayı Koklamak (Packet Sniffing)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 2.1: HAVAYI KOKLAMAK (PACKET SNIFFING) ---]", MAVI)
    yavas_yaz("Sentinus operasyonundan bir gün sonra. Yağmurlu bir öğleden sonra.", BEYAZ)
    yavas_yaz("Kalabalık, loş bir üçüncü nesil kahve dükkanındasın. Arka planda caz çalıyor.", BEYAZ)
    yavas_yaz("Haberlerde Sentinus Teknoloji'nin veri sızıntısıyla çöküşünü okuyorsun.", BEYAZ)
    yavas_yaz("Aniden dizüstü bilgisayarındaki müzik kesiliyor. Wi-Fi bağlantın 1-2 saniyeliğine koptu.", SARI)
    yavas_yaz("Bunun basit bir dalgalanma olmadığını, bir 'Deauth' (Bağlantı Koparma) sinyali olduğunu biliyorsun.", SARI)
    enter_bekle()

    yavas_yaz("Yan masada genç bir kadın çalışıyor. Köşede ise kapüşonlu, şüpheli bir tip var.", BEYAZ)
    yavas_yaz("Ağda neler döndüğünü görmek için Wi-Fi adaptörünü (wlan0) 'Monitor' (Dinleme) moduna almalısın.", BEYAZ)
    
    while True:
        print("\nİpucu: Airmon-ng aracını kullanarak wlan0 arayüzünü dinleme moduna al. (Örn: airmon-ng start wlan0)")
        komut = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}").strip().lower()
        
        if "airmon-ng start wlan0" in komut:
            yavas_yaz("\n[+] Fiziksel arayüz 'wlan0' Monitor moda geçirildi.", YESIL)
            yavas_yaz("[+] Yeni arayüz adı: 'wlan0mon'", CYAN)
            break
        else:
            yavas_yaz("[-] Komut hatalı. 'airmon-ng start wlan0' komutunu girmelisin.", KIRMIZI)

    yavas_yaz("\nŞimdi havadaki paketleri yakalamak için ağı dinlemelisin.", BEYAZ)
    
    while True:
        print("İpucu: Airodump-ng ile dinleme arayüzünü başlat. (Örn: airodump-ng wlan0mon)")
        komut = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}").strip().lower()
        
        if "airodump-ng wlan0mon" in komut:
            yukleme_cubugu("802.11 Ağ Trafiği Yakalanıyor", 2.0)
            ekran_temizle()
            yavas_yaz("BSSID              PWR  Beacons    #Data, #/s  CH   MB   ENC CIPHER  AUTH ESSID", KALIN)
            yavas_yaz("AA:BB:CC:DD:EE:FF  -45      124        0    0   6   54e  WPA2 CCMP   PSK  Kafe_Guest", BEYAZ)
            yavas_yaz("00:11:22:33:44:55  -30      542     2104  142   6   54e  OPN              Kafe_Guest (EVIL TWIN!)", KIRMIZI + KALIN)
            print("")
            yavas_yaz("BSSID              STATION            PWR   Rate    Lost    Frames  Notes", KALIN)
            yavas_yaz("00:11:22:33:44:55  11:22:33:44:55:66  -35    0 - 24      0     5241", SARI)
            
            yavas_yaz("\n[!] KRİTİK TEHDİT TESPİT EDİLDİ!", KIRMIZI)
            yavas_yaz("Köşedeki saldırgan '00:11:22:33:44:55' MAC adresiyle şifresiz sahte bir ağ (Evil Twin) kurmuş.", BEYAZ)
            yavas_yaz("Yan masadaki kadının cihazını (11:22:33:44:55:66) Deauth ile ana ağdan koparıp kendi ağına bağlamış.", BEYAZ)
            yavas_yaz("Tüm şifresiz verilerini (MITM) okuyor!", KIRMIZI)
            enter_bekle()
            
            envantere_ekle("Saldırgan MAC: 00:11:22:33:44:55")
            envantere_ekle("Kurban MAC: 11:22:33:44:55:66")
            kaydet(2, 2)
            return True
        else:
            yavas_yaz("[-] Komut hatalı. Monitör arayüzünü (wlan0mon) dinlemelisin.", KIRMIZI)

def alt_bolum_2_2():
    """Alt Bölüm 2.2: Avcıyı Avlamak (Hack-back)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 2.2: AVCIYI AVLAMAK (HACK-BACK) ---]", MAVI)
    yavas_yaz("Kadın durumun farkında değil. Onu uyarmak vakit kaybettirir.", BEYAZ)
    yavas_yaz("Doğrudan saldırgana saldırmalısın. Sahte ağın ve kurbanın MAC adresini tespit ettin.", BEYAZ)
    yavas_yaz("Saldırgana kendi ilacıyla, agresif bir Deauth (DOS) saldırısıyla karşılık vermelisin.", SARI)
    enter_bekle()

    while True:
        print("\nSaldırganı ağdan düşürmek için Aireplay-ng kullanmalısın.")
        print(f" İpucu: aireplay-ng --deauth 0 -a [SAHTE_AĞ_MAC] -c [SALDIRGAN_MAC] wlan0mon")
        print(f" Not: Hedef ağ (BSSID) '00:11:22:33:44:55', kurbanı hedef almak yerine doğrudan ağa broadcast (0) yapabilirsin veya saldırganın cihazını hedef alabilirsin.")
        print(f" Beklenen Komut: aireplay-ng --deauth 0 -a 00:11:22:33:44:55 wlan0mon")
        
        komut = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}").strip().lower()
        
        if "aireplay-ng" in komut and "--deauth" in komut and "00:11:22:33:44:55" in komut and "wlan0mon" in komut:
            yavas_yaz("\n[*] Deauth paketleri enjekte ediliyor...", CYAN)
            yukleme_cubugu("Agresif Deauth Saldırısı Başlatıldı", 2.5)
            yavas_yaz("Sending 64 directed DeAuth. STMAC: [FF:FF:FF:FF:FF:FF] [ 64|64 ACKs]", YESIL)
            yavas_yaz("Sending 64 directed DeAuth. STMAC: [FF:FF:FF:FF:FF:FF] [128|128 ACKs]", YESIL)
            
            yavas_yaz("\n[+] VURUŞ BAŞARILI!", MAGENTA + KALIN)
            yavas_yaz("Köşedeki kapüşonlu adamın ekranı donuyor. Ağ adaptörü aşırı yüklenmeden çöktü.", BEYAZ)
            yavas_yaz("Adam sinirle masaya vuruyor, bilgisayarını sertçe kapatıp kafeyi hızla terk ediyor.", BEYAZ)
            yavas_yaz("Avcı, av oldu.", CYAN)
            enter_bekle()
            
            kaydet(2, 3)
            return True
        else:
            yavas_yaz("[-] Eksik veya hatalı komut. Deauth parametrelerini ve MAC adresini doğru girdiğinden emin ol.", KIRMIZI)

def alt_bolum_2_3():
    """Alt Bölüm 2.3: Hayalet Dokunuş ve Yeni Belalar (Exit & Hook)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 2.3: HAYALET DOKUNUŞ VE YENİ BELALAR ---]", MAVI)
    yavas_yaz("Saldırgan kaçtı. Kadının bilgisayarı tekrar kafenin güvenli orijinal ağına bağlandı.", BEYAZ)
    yavas_yaz("Kadın derin bir nefes alıp çalışmasına devam ediyor.", BEYAZ)
    yavas_yaz("Ona görünmeden, terminal üzerinden küçük bir not bırakıp çıkmak istiyorsun.", BEYAZ)
    enter_bekle()

    while True:
        print("\nÖnce notu oluştur, sonra kurbanın açık airdrop/paylaşım portuna gönder.")
        print(f" İpucu: echo \"Ağ trafiğin dinleniyordu. VPN kullan. -Vigilante\" > uyari.txt")
        
        komut_echo = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}").strip()
        
        if "echo" in komut_echo and "uyari.txt" in komut_echo:
            yavas_yaz("[+] Dosya 'uyari.txt' oluşturuldu.", YESIL)
            
            print(f" İpucu: scp uyari.txt kurban@192.168.1.45:/Desktop/")
            while True:
                komut_scp = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}").strip()
                if "scp" in komut_scp and "uyari.txt" in komut_scp:
                    yukleme_cubugu("Dosya Transfer Ediliyor", 1.5)
                    yavas_yaz("\n[+] Dosya başarıyla iletildi.", YESIL)
                    yavas_yaz("Yan masadan ufak bir bildirim sesi geliyor. Kadın ekrandaki notu okuyor,", BEYAZ)
                    yavas_yaz("gözleri büyüyor ve etrafına bakınıyor. Sen çoktan bilgisayarını kapatıp", BEYAZ)
                    yavas_yaz("kafeden çıkmaya hazırlanıyorsun.", BEYAZ)
                    enter_bekle()
                    
                    # BÜYÜK TWIST (HOOK)
                    ekran_temizle()
                    yavas_yaz("[!] BİLİNMEYEN BİR AĞ BAĞLANTISI TESPİT EDİLDİ", KIRMIZI + KALIN)
                    yavas_yaz("[*] Gelen paket: PGP_ENCRYPTED_MESSAGE", SARI)
                    yukleme_cubugu("Şifre Çözülüyor", 3.0)
                    
                    yavas_yaz("\n--- PGP DECRYPTED MESSAGE ---", MAGENTA)
                    yavas_yaz("'Sıradan bir script-kiddie'yi oyuncak ettin Vigilante.'", BEYAZ)
                    yavas_yaz("'Ama o adam bizim adımıza bir veri sızdırma operasyonu yapıyordu.'", BEYAZ)
                    yavas_yaz("'Hedefimizi kurtardın, ama dikkatimizi de çektin.'", BEYAZ)
                    yavas_yaz("'Yakında görüşeceğiz.'", KIRMIZI + KALIN)
                    yavas_yaz("-----------------------------", MAGENTA)
                    
                    yavas_yaz("\nAnlıyorsun ki o saldırgan yalnız değildi. Arkasında büyük bir yeraltı örgütü var.", SARI)
                    yavas_yaz("Ve o kız, sıradan biri değildi...", SARI)
                    
                    envantere_ekle("Gizemli PGP Mesajı")
                    enter_bekle()
                    
                    kaydet(3, 1)
                    yavas_yaz("[✔] BÖLÜM 2 TAMAMLANDI. Operasyon: Yeraltı (Bölüm 3) kilitleri açılıyor...", CYAN)
                    time.sleep(2)
                    return True
                else:
                    yavas_yaz("[-] Transfer komutu hatalı. scp kullanarak dosyayı göndermelisin.", KIRMIZI)
        else:
            yavas_yaz("[-] echo komutunu yanlış kullandın. Metni uyari.txt içine yönlendir.", KIRMIZI)