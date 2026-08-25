# Dosya Yolu: assets/bolum_3.py

from motor import yavas_yaz, kaydet, envantere_ekle, enter_bekle, yukleme_cubugu, ekran_temizle
from motor import YESIL, KIRMIZI, SARI, MAVI, BEYAZ, CYAN, MAGENTA, KALIN
import time

def baslat(alt_bolum):
    """
    Bölüm 3: Operasyon Yeraltı (Karanlık Ağ ve Karar Anı).
    Checkpoint mekanizması (alt_bolum) ile kaldığı yerden devam eder.
    """
    if alt_bolum == 1:
        sonuc = alt_bolum_3_1()
        if sonuc:
            alt_bolum = 2
        else:
            return 3, 1

    if alt_bolum == 2:
        sonuc = alt_bolum_3_2()
        if sonuc:
            alt_bolum = 3
        else:
            return 3, 2

    if alt_bolum == 3:
        sonuc = alt_bolum_3_3()
        if sonuc:
            # Oyun tamamen bitiyor. main.py'daki 99. durum (Oyun Sonu) tetiklenecek.
            return 99, 1
        else:
            return 3, 3

    return 3, 1

def alt_bolum_3_1():
    """Alt Bölüm 3.1: Tavşan Deliğine İniş (Decryption & OPSEC)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 3.1: TAVŞAN DELİĞİNE İNİŞ ---]", MAVI)
    yavas_yaz("Olaydan üç gün sonra. Şehrin dışındaki güvenli evindesin (Safehouse).", BEYAZ)
    yavas_yaz("Panjurlar kapalı. Sadece üç monitörünün yaydığı yeşil-siyah ışık yüzünü aydınlatıyor.", BEYAZ)
    yavas_yaz("Kafedeyken terminaline düşen o gizemli PGP şifreli mesaj günlerdir seni bekliyor.", BEYAZ)
    yavas_yaz("Önce kimliğini gizlemeli, sonra mesajı çözmelisin.", SARI)
    enter_bekle()

    while True:
        print("\nAğ trafiğini Proxychains ve Tor üzerinden yönlendirmelisin.")
        print(f" İpucu: proxychains service tor start")
        komut = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}").strip().lower()
        
        if "proxychains" in komut and "tor" in komut:
            yavas_yaz("\n[+] Tor servisi başlatılıyor...", CYAN)
            yukleme_cubugu("Düğümler (Nodes) Kuruluyor [İsviçre -> İzlanda -> Panama]", 2.0)
            yavas_yaz("[+] İzolasyon sağlandı. IP adresiniz takip edilemez (Untraceable).", YESIL)
            break
        else:
            yavas_yaz("[-] OPSEC hatası! Önce proxychains ile Tor servisini başlat.", KIRMIZI)

    while True:
        print("\nŞimdi envanterindeki şifreli mesajı (gizemli_mesaj.asc) çözme vakti.")
        print(f" İpucu: gpg --decrypt gizemli_mesaj.asc")
        komut = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}").strip().lower()
        
        if "gpg" in komut and "decrypt" in komut and "gizemli_mesaj.asc" in komut:
            yukleme_cubugu("PGP Anahtarları Kırılıyor", 2.0)
            yavas_yaz("\n[+] Mesaj Çözüldü:", YESIL)
            yavas_yaz("-----------------------------------------", MAGENTA)
            yavas_yaz("Bratva C2 Sunucusu: bratva_c2_node_99.onion", BEYAZ)
            yavas_yaz("Kimlik: anon", BEYAZ)
            yavas_yaz("Ekte sana özel tek kullanımlık RSA anahtarı (rsa_key) bırakıldı.", BEYAZ)
            yavas_yaz("Cesaretin varsa gel ve konuşalım.", KIRMIZI)
            yavas_yaz("-----------------------------------------", MAGENTA)
            enter_bekle()
            
            yavas_yaz("Gizli Dark Web sunucusuna bağlanma vakti geldi.", BEYAZ)
            
            while True:
                print(f"\nİpucu: proxychains ssh -i rsa_key anon@bratva_c2_node_99.onion")
                ssh_komut = input(f"{SARI}\nroot@vigilante:~# {BEYAZ}").strip().lower()
                
                if "proxychains" in ssh_komut and "ssh" in ssh_komut and "rsa_key" in ssh_komut and "anon@" in ssh_komut:
                    yukleme_cubugu("Onion Router Üzerinden Tünelleniyor", 2.5)
                    yavas_yaz("\n[+] BAĞLANTI KURULDU.", YESIL)
                    kaydet(3, 2)
                    return True
                else:
                    yavas_yaz("[-] Bağlantı reddedildi. proxychains ve rsa_key kullanarak bağlanmayı dene.", KIRMIZI)
        else:
            yavas_yaz("[-] Komut hatalı. gpg ile mesajı decrypt etmelisin.", KIRMIZI)

def alt_bolum_3_2():
    """Alt Bölüm 3.2: Şeytanla Canlı Sohbet ve Gizli Keşif (The Negotiation & Stealth Recon)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 3.2: ŞEYTANLA PAZARLIK ---]", MAVI)
    yavas_yaz("Standart bir terminal yerine, kan kırmızısı bir ASCII art ve sohbet arayüzü belirdi.", BEYAZ)
    yavas_yaz("Karşındaki operatörün kod adı: IVAN.", KIRMIZI)
    enter_bekle()

    yavas_yaz("IVAN: Sentinus'u çökerttiğinde yetenekli bir idealist olduğunu düşündük.", KIRMIZI)
    yavas_yaz("IVAN: Ama kafedeki operasyonumuzu baltaladığında işin rengi değişti.", KIRMIZI)
    yavas_yaz("IVAN: O kurtardığın kadın, Avrupa Merkez Bankası'nın Sıfırıncı Gün (Zero-Day) zafiyetini taşıyordu.", KIRMIZI)
    yavas_yaz("IVAN: Biz o kodla milyarlarca dolar transfer edecektik. İşimi bozdun Vigilante.", KIRMIZI)
    time.sleep(1)
    
    yavas_yaz("\n[SİSTEM]: Ivan mesaj yazıyor...", CYAN)
    time.sleep(2)
    yavas_yaz("IVAN: Sana bir şans vereceğiz. Kadının bilgisayarına bıraktığın dosyayla bir backdoor açtığını biliyoruz.", KIRMIZI)
    yavas_yaz("IVAN: Zero-Day dosyasını oradan çekip bu sunucuya yükle.", KIRMIZI)
    yavas_yaz("IVAN: Karşılığında cüzdanına takip edilemez 500 BTC aktaralım. Kendi hayatını da kurtarırsın.", KIRMIZI)
    
    yavas_yaz("\n[!] Düşünmek için vaktin var. Ivan'ın kibri, senin yetkilerini tam kısıtlamamasını sağladı.", SARI)
    yavas_yaz("[!] O sana yazarken, terminali arka plana alıp sunucuda sessizce keşif yapabilirsin.", SARI)
    enter_bekle()

    while True:
        print("\nSessizce sunucudaki veritabanı dosyalarını ara.")
        print(f" İpucu: find / -name \"*.db\"")
        komut = input(f"{SARI}\nanon@bratva-c2:~$ {BEYAZ}").strip().lower()
        
        if "find" in komut and ".db" in komut:
            yavas_yaz("\n[*] Sessiz tarama yapılıyor...", CYAN)
            time.sleep(1.5)
            yavas_yaz("[+] Kritik Dosya Bulundu: /var/www/hidden_db/master_syndicate.db", YESIL + KALIN)
            yavas_yaz("    (Açıklama: Rus Mafyasının tüm kiralık katil ve kara para aklama ağlarının IP logları)", BEYAZ)
            envantere_ekle("Bratva Veritabanı Lokasyonu: /var/www/hidden_db/master_syndicate.db")
            enter_bekle()
            
            yavas_yaz("IVAN: Süren doluyor Vigilante. Parayı alıp bizimle mi çalışacaksın, yoksa ölecek misin?", KIRMIZI)
            kaydet(3, 3)
            return True
        else:
            yavas_yaz("[-] Yanlış komut! Ivan fark etmeden 'find' komutuyla .db dosyalarını aramaya çalış.", KIRMIZI)

def alt_bolum_3_3():
    """Alt Bölüm 3.3: Yol Ayrımı (The Ultimate Choice)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 3.3: YOL AYRIMI ---]", MAVI)
    yavas_yaz("Karar anı geldi.", KALIN)
    yavas_yaz("Bir yanda kızı hackleyip 500 BTC alarak zengin (ve bir suçlu) olmak var.", BEYAZ)
    yavas_yaz("Diğer yanda mafya sunucusundaki logları silip onları ifşa ederek Vigilante (Adalet Savaşçısı) olmak var.", BEYAZ)
    enter_bekle()

    while True:
        print("\nSEÇİMİNİ YAP (Geri dönüşü yoktur):")
        print(f" {KIRMIZI}[YOL A - KARANLIK TARAF]{BEYAZ} Kıza saldır, veriyi çal. Komut: ./extract_zeroday.sh")
        print(f" {CYAN}[YOL B - VİGİLANTE YOLU]{BEYAZ} Mafya verisini parçala ve sunucuyu çökert. Komut: shred -uz /var/www/hidden_db/* && rm -rf / --no-preserve-root")
        
        secim = input(f"{SARI}\nanon@bratva-c2:~$ {BEYAZ}").strip().lower()
        
        if "./extract_zeroday.sh" in secim:
            ekran_temizle()
            yavas_yaz("[*] Zero-Day exploit script'i çalıştırılıyor...", KIRMIZI)
            yukleme_cubugu("Kurbanın Bilgisayarına Sızılıyor (Backdoor)", 2.0)
            yukleme_cubugu("Veriler Bratva Sunucusuna Aktarılıyor", 2.0)
            
            yavas_yaz("\n[+] 500 BTC TRANSFER ONAYLANDI. CÜZDAN BİLGİLERİ GÜNCELLENDİ.", YESIL)
            yavas_yaz("IVAN: Aramıza hoş geldin Vigilante.", KIRMIZI + KALIN)
            yavas_yaz("[!] Artık Interpol'ün en çok arananlar listesindesin. Sen artık bir Black Hat'sin.", KIRMIZI)
            enter_bekle()
            return True
            
        elif "shred" in secim and "rm -rf /" in secim:
            ekran_temizle()
            yavas_yaz("[*] Bratva veritabanı parçalanıyor (Geri getirilemez şekilde siliniyor)...", CYAN)
            yukleme_cubugu("Shredding /var/www/hidden_db/*", 2.0)
            yavas_yaz("\n[+] Veritabanı başarıyla silindi ve Interpol'e log kopyaları sızdırıldı.", YESIL)
            
            yavas_yaz("\n[*] C2 Sunucusu intihara sürükleniyor (rm -rf /)...", CYAN)
            time.sleep(1)
            yavas_yaz("IVAN: Ne yapıyorsun?! Bağlantıyı kesin! HEMEN!", KIRMIZI + KALIN)
            yavas_yaz("rm: cannot remove '/sys': Device or resource busy", BEYAZ)
            yavas_yaz("rm: cannot remove '/proc': Device or resource busy", BEYAZ)
            yavas_yaz("Connection Reset by Peer.", KIRMIZI)
            
            yavas_yaz("\n[+] SUNUCU ÇÖKTÜ. RUS MAFYASI İFŞA OLDU.", CYAN + KALIN)
            yavas_yaz("Kızı kurtardın. Örgütü çökerttin. Artık hem yeraltının hem devletlerin peşinde olduğu bir efsanesin.", CYAN)
            yavas_yaz("Gerçek bir Vigilante.", CYAN)
            enter_bekle()
            return True
            
        else:
            yavas_yaz("[-] Kararını netleştir. Tarafını seç ve tam komutu gir.", KIRMIZI)