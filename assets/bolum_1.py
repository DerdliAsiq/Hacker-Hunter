# Dosya Yolu: assets/bolum_1.py

from motor import yavas_yaz, kaydet, envantere_ekle, enter_bekle, yukleme_cubugu, ekran_temizle
from motor import YESIL, KIRMIZI, SARI, MAVI, BEYAZ, CYAN, MAGENTA, KALIN
import time

def baslat(alt_bolum):
    """
    Bölüm 1: Operasyon Şirket (Sentinus Teknoloji Sızması).
    Checkpoint mekanizması (alt_bolum) ile kaldığı yerden devam eder.
    """
    if alt_bolum == 1:
        sonuc = alt_bolum_1_1()
        if sonuc:
            alt_bolum = 2
        else:
            return 1, 1

    if alt_bolum == 2:
        sonuc = alt_bolum_1_2()
        if sonuc:
            alt_bolum = 3
        else:
            return 1, 2

    if alt_bolum == 3:
        sonuc = alt_bolum_1_3()
        if sonuc:
            return 2, 1
        else:
            return 1, 3

    return 1, 1

def alt_bolum_1_1():
    """Alt Bölüm 1.1: Keşif ve OSINT (Ağ Taraması)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 1.1: KEŞİF VE OSINT ---]", MAVI)
    yavas_yaz("Saat gece 02:00. Monitörün yaydığı mavi ışık odanı aydınlatıyor.", BEYAZ)
    yavas_yaz("Hedef: 'Sentinus Teknoloji'. Milyonlarca insanın mahrem verilerini yasadışı yollarla", BEYAZ)
    yavas_yaz("karanlık ağdaki tüccarlara satan bu veri şirketini ifşa etmek üzeresin.", BEYAZ)
    yavas_yaz("Şirketin ana ağ IP bloğu tespit edildi: 192.168.45.10", SARI)
    yavas_yaz("Sistem yöneticisi 'Admin Sabri'nin tembel ve güvensiz yapılandırmaları biliniyor.", SARI)
    enter_bekle()

    yavas_yaz("[*] Proxychains aktif edildi. IP yönlendirmesi gizli.", CYAN)
    yavas_yaz("[*] Sentinus Teknoloji ağ geçidi taranmayı bekliyor...", CYAN)
    
    while True:
        print("\nGerçek bir terminal komutu girerek hedefi taramalısın:")
        print(f" İpucu: Nmap parametreleri kullanabilirsin (Örn: nmap -sS -f 192.168.45.10 veya nmap -A -T4 192.168.45.10)")
        
        komut = input(f"{SARI}\nroot@vigilante:~/sentinus# {BEYAZ}").strip()
        
        # Kullanıcının komut içinde nmap ve IP kullanıp kullanmadığını kontrol ediyoruz
        if "nmap" in komut.lower() and "192.168.45.10" in komut:
            if "-a" in komut.lower() or "-t4" in komut.lower():
                yavas_yaz("\n[!] DIKKAT! Agresif tarama güvenlik duvarına takıldı!", KIRMIZI)
                yavas_yaz("[!] Kurumsal SOC ekibi IP adresini karalisteye (blacklist) aldı. Bağlantı koptu.", KIRMIZI)
                yavas_yaz("[!] VPN tüneli değiştiriliyor, tekrar denemelisin...\n", SARI)
                time.sleep(2)
            elif "-ss" in komut.lower() or "-f" in komut.lower() or len(komut.split()) >= 2:
                yavas_yaz("\n[+] Komut işleniyor...", CYAN)
                yukleme_cubugu("Sessiz SYN Taraması Gerçekleştiriliyor", 2.0)
                yavas_yaz("[+] Sessiz tarama başarıyla tamamlandı. Güvenlik duvarı baypas edildi.", YESIL)
                yavas_yaz("[+] İki kritik port açık tespit edildi:", CYAN)
                yavas_yaz("    -> Port 22 (SSH - Uzaktan Yönetim)", BEYAZ)
                yavas_yaz("    -> Port 445 (SMB - Paylaşım Dosya Servisi)", BEYAZ)
                enter_bekle()
                
                kaydet(1, 2)
                return True
            else:
                yavas_yaz("\n[!] Eksik veya yanlış tarama parametresi! Doğru bayrakları kullandığından emin ol.", KIRMIZI)
        else:
            yavas_yaz("\n[-] Geçersiz komut veya hedef IP uyuşmuyor. 'nmap -sS -f 192.168.45.10' deneyebilirsin.", KIRMIZI)

def alt_bolum_1_2():
    """Alt Bölüm 1.2: İçeri Sızma (Exploitation)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 1.2: İÇERİ SIZMA (EXPLOITATION) ---]", MAVI)
    yavas_yaz("Portlar açık ancak SSH kapısı şifre istiyor. Doğrudan kaba kuvvet (brute-force)", BEYAZ)
    yavas_yaz("denemek gürültülü olur. Sabri'nin tembelliklerinden birini yakalamalısın.", BEYAZ)
    enter_bekle()

    yavas_yaz("[*] 445 portundaki SMB servisine Anonim (Null Session) bağlantı deneniyor...", CYAN)
    yukleme_cubugu("SMB Protokolü Yoklanıyor", 1.5)
    yavas_yaz("[+] BİNGO! Sabri, tüm şirket ağının görebileceği şekilde 'Sabrinin_Sirlari'", YESIL)
    yavas_yaz("    adında şifresiz ortak bir paylaşım klasörü açık bırakmış!", YESIL)
    
    envantere_ekle("Paylaşım: 'Sabrinin_Sirlari' (SMB 445)")
    enter_bekle()

    while True:
        print("\nPaylaşımın içindesin. Dosyaları listelemek için komut gir:")
        print(f" İpucu: smbclient komutları veya doğrudan dosya okuma komutları kullanabilirsin (Örn: ls veya cat sabri_notlar.txt)")
        
        komut = input(f"{SARI}\nroot@vigilante:~/sentinus/smb# {BEYAZ}").strip().lower()
        
        if "ls" in komut or "dir" in komut:
            print("\nPaylaşımdaki dosyalar:")
            print(" - sirket_duguncun_fotolari.zip")
            print(" - sabri_notlar.txt")
        elif "cat sabri_notlar.txt" in komut or "sabri_notlar.txt" in komut:
            yavas_yaz("\n[+] 'sabri_notlar.txt' dosyası okunuyor...", CYAN)
            yavas_yaz("Not içeriği: 'Unutma Sabri! SSH şifren her zamanki gibi zayıf olmasın dediler ama", SAYS := SARI)
            yavas_yaz("kuruluş yılımız olan 2024 ve adımın baş harfi... Kafam karışmasın diye 123456 yaptım.'", SARI)
            yavas_yaz("[+] İpucu yakalandı: Parola '123456'", YESIL)
            
            envantere_ekle("Parola İpucu: '123456'")
            enter_bekle()
            
            yavas_yaz("Şimdi elde ettiğin kimlik bilgileriyle SSH üzerinden sunucuya bağlanmalısın.", BEYAZ)
            yavas_yaz("İpucu: ssh sabri@192.168.45.10 komutunu kullan.", CYAN)
            
            while True:
                ssh_komut = input(f"{SARI}\nroot@vigilante:~/sentinus# {BEYAZ}").strip()
                if "ssh" in ssh_komut.lower() and "sabri" in ssh_komut.lower():
                    yavas_yaz("[*] SSH tüneli kuruluyor...", CYAN)
                    parola = input("Parola: ")
                    if parola == "123456":
                        yukleme_cubugu("Oturum Açılıyor", 1.5)
                        yavas_yaz("\n[+] GİRİŞ BAŞARILI! Sentinus sunucusundasın.", YESIL)
                        yavas_yaz("[+] Yetki Seviyesi: Düşük Kullanıcı (UID: 1001 - sabri)", BEYAZ)
                        enter_bekle()
                        kaydet(1, 3)
                        return True
                    else:
                        yavas_yaz("[-] Hatalı parola! Notlardaki ipucunu hatırla.", KIRMIZI)
                else:
                    yavas_yaz("[-] Geçersiz komut. Doğru SSH komutunu gir.", KIRMIZI)
        else:
            yavas_yaz("[-] Geçersiz komut. 'ls' ile dosyaları listeleyebilirsin.", KIRMIZI)

def alt_bolum_1_3():
    """Alt Bölüm 1.3: Yetki Yükseltme ve Veri Sızdırma (Post-Exploitation)"""
    ekran_temizle()
    yavas_yaz("[--- BÖLÜM 1.3: YETKİ YÜKSELTME VE İFŞA ---]", MAVI)
    yavas_yaz("Sisteme 'sabri' kullanıcısı olarak sızdın ancak asıl veritabanı yedeği", BEYAZ)
    yavas_yaz("('/root/sentinus_master_dump.sql') yalnızca Root yetkisi olanlarca okunabilir.", BEYAZ)
    yavas_yaz("İçeride doğru terminal komutlarıyla keşif yapman ve yetki yükseltmen gerekiyor.", BEYAZ)
    enter_bekle()

    while True:
        print("\nSistemdesin. Yetki yükseltmek veya keşif yapmak için komut gir:")
        print(f" İpucu: sudo yapılandırmalarını kontrol etmek için 'sudo -l' yazabilirsin.")
        
        komut = input(f"{SARI}\nsabri@sentinus-srv01:~$ {BEYAZ}").strip().lower()
        
        if "sudo -l" in komut:
            yavas_yaz("\n[+] 'sudo -l' komutu çalıştırılıyor...", CYAN)
            time.sleep(1)
            yavas_yaz("Ekranda beliren yapılandırma:", BEYAZ)
            yavas_yaz("Matching Defaults entries for sabri on sentinus-srv01:", CYAN)
            yavas_yaz("    env_reset, mail_badpass, secure_path=/usr/local/sbin:/usr/local/bin", CYAN)
            yavas_yaz("User sabri may run the following commands on sentinus-srv01:", CYAN)
            yavas_yaz("    (ALL : ALL) NOPASSWD: ALL", YESIL + KALIN)
            
            yavas_yaz("\n[+] İnanılmaz! Sabri kendi hesabına şifresiz root yetkisi vermiş!", YESIL)
            yavas_yaz("Şimdi root yetkisini almak için terminale komut gir (İpucu: sudo su)", CYAN)
            
            while True:
                root_komut = input(f"{SARI}\nsabri@sentinus-srv01:~$ {BEYAZ}").strip().lower()
                if "sudo su" in root_komut or "sudo -i" in root_komut:
                    yavas_yaz("[*] Komut çalıştırılıyor...", CYAN)
                    yukleme_cubugu("Root Bağlamı Yükleniyor", 1.5)
                    yavas_yaz("\n[+++] ROOT YETKİSİ ELDE EDİLDİ (UID: 0) [+++]", MAGENTA + KALIN)
                    
                    yavas_yaz("\nŞimdi master veritabanı yedeğini kendi lokal diskine çekmen ve izleri silmen gerekiyor.", BEYAZ)
                    yavas_yaz("İpucu: Dosyayı çekmek için 'get /root/sentinus_master_dump.sql' yazabilirsin.", CYAN)
                    
                    while True:
                        exfil_komut = input(f"{SARI}\nroot@sentinus-srv01:~# {BEYAZ}").strip().lower()
                        if "get" in exfil_komut or "scp" in exfil_komut or "cp" in exfil_komut:
                            yukleme_cubugu("Veriler Sızdırılıyor (Exfiltration)", 2.5)
                            envantere_ekle("Root Flag & Sentinus Master Data Dump")
                            yavas_yaz("\n[+] Tüm veriler başarıyla indirildi ve gazetecilere güvenli kanaldan iletildi.", YESIL)
                            
                            yavas_yaz("Son olarak güvenlik loglarını temizleyip iz bırakmadan ayrılmalısın.", BEYAZ)
                            yavas_yaz("İpucu: Logları silmek için 'rm /var/log/auth.log' yazabilirsin.", CYAN)
                            
                            while True:
                                clean_komut = input(f"{SARI}\nroot@sentinus-srv01:~# {BEYAZ}").strip().lower()
                                if "rm" in clean_komut or "history" in clean_komut or "truncate" in clean_komut:
                                    yavas_yaz("[*] İzler temizleniyor...", CYAN)
                                    time.sleep(1)
                                    yavas_yaz("[+] İzler (/var/log/auth.log) başarıyla silindi. Sentinus Teknoloji çökmek üzere.", YESIL)
                                    enter_bekle()
                                    
                                    kaydet(2, 1)
                                    yavas_yaz("[✔] BÖLÜM 1 TAMAMLANDI. Operasyon: Kafe (Bölüm 2) için altyapı hazırlanıyor...", CYAN)
                                    time.sleep(2)
                                    return True
                                else:
                                    yavas_yaz("[-] Doğru temizlik komutunu girmelisin (Örn: rm /var/log/auth.log).", KIRMIZI)
                        else:
                            yavas_yaz("[-] Veriyi sızdırmak için 'get' komutunu kullanmalısın.", KIRMIZI)
                else:
                    yavas_yaz("[-] Root yetkisi almak için 'sudo su' yazmalısın.", KIRMIZI)
        elif "gcc" in komut or "exploit" in komut:
            yavas_yaz("\n[!] Derleme sırasında GCC hata verdi ve sistem çekirdeği panikledi (Kernel Panic).", KIRMIZI)
            yavas_yaz("[!] SOC alarmları patladı. Güvenlik ekibi oturumunu sonlandırdı. Başa dönüyorsun.", KIRMIZI)
            time.sleep(2)
            return False
        else:
            yavas_yaz("[-] Bilinmeyen komut. 'sudo -l' ile yetkilerini kontrol etmeyi dene.", KIRMIZI)