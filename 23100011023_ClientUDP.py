# UDP istemci kodumu yazıyorum
# UDP bağlantısız bir protokol, bu yüzden TCP'deki gibi connect yok
# İlk gönderilen datagram kullanıcı adı olarak sunucuya iletiliyor

import socket       # ağ soket işlemleri için
import threading    # aynı anda okuma ve yazma için
import sys          # programı sonlandırmak için

# Bağlantı ayarları
SUNUCU_IP    = "127.0.0.1"    # sunucu adresi
UDP_KANAL    = 12346           # sunucunun dinlediği UDP portu
PAKET_BOYUTU = 1024            # tek seferde okunacak maksimum byte


# SUNUCUDAN GELEN MESAJLARI DİNLEYEN FONKSİYON
# Kayıt tamamlandıktan sonra arka planda çalışıyor

def sunucudan_dinle(soket: socket.socket):
    # Sürekli döngüde sunucudan gelen UDP paketlerini bekliyorum
    while True:
        try:
            gelen, _ = soket.recvfrom(PAKET_BOYUTU)
            if not gelen:
                break
            # Gelen mesajı ekrana yazdırıyorum
            print(gelen.decode("utf-8"), end="", flush=True)
        except OSError:
            # Soket kapatıldıysa döngüden çıkıyorum
            break
    sys.exit(0)


# KULLANICI ADI KAYIT FONKSİYONU
# İlk datagram isim olarak gönderiliyor
# Sunucu kabul edene kadar döngüde kalıyorum

def kullanici_adi_kaydet(soket: socket.socket, sunucu_adresi: tuple) -> bool:
    # Geçerli bir kullanıcı adı alana kadar döngüde kalıyorum
    while True:
        girilen_isim = input("Kullanıcı adınızı giriniz: ").strip()

        if not girilen_isim:
            # Boş isim olmamalı
            print("Kullanıcı adı boş bırakılamaz, tekrar deneyin.")
            continue

        # İlk datagramı gönderiyorum, sunucu bunu isim olarak algılıyor
        soket.sendto(girilen_isim.encode("utf-8"), sunucu_adresi)

        # Sunucunun yanıtını bekliyorum, 5 saniye içinde gelmezse hata ver
        soket.settimeout(5.0)
        try:
            while True:
                yanit_verisi, _ = soket.recvfrom(PAKET_BOYUTU)
                sunucu_yaniti = yanit_verisi.decode("utf-8").strip()

                if "zaten sohbet" in sunucu_yaniti:
                    # Bu isim alınmış, farklı isim denemem lazım
                    print(sunucu_yaniti)
                    break                # iç döngüden çık, dış döngü yeni isim sorar

                elif sunucu_yaniti.startswith("Hoşgeldiniz"):
                    # Kayıt başarılı
                    print(sunucu_yaniti)
                    return True          # kayıt tamam

                else:
                    # Kayıt beklerken başka bir broadcast mesajı gelmiş olabilir
                    # Ekrana basıp beklemeye devam ediyorum
                    print(sunucu_yaniti)

        except socket.timeout:
            # 5 saniye içinde yanıt gelmedi
            print("[HATA] Sunucu cevap vermedi. Sunucunun calistigini kontrol edin.")
            return False

        finally:
            soket.settimeout(None)   # timeout'u temizliyorum


# ANA FONKSİYON

def baglan_ve_mesajlas():
    # UDP soketi oluşturuyorum
    soket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    soket.bind(("", 0))              # işletim sistemi boş port atasın

    sunucu_adresi = (SUNUCU_IP, UDP_KANAL)
    print(f"[UDP ISTEMCI] Sunucuya baglaniliyor ({SUNUCU_IP}:{UDP_KANAL})")

    # Önce kullanıcı adı kaydını tamamlıyorum
    if not kullanici_adi_kaydet(soket, sunucu_adresi):
        soket.close()
        return                       # kayıt olmadan devam edemem

    # Kayıt tamam, arka planda mesaj dinleme thread'ini başlatıyorum
    dinleme_threadi = threading.Thread(
        target=sunucudan_dinle,
        args=(soket,),
        daemon=True
    )
    dinleme_threadi.start()

    # Kullanıcıdan mesaj alıp sunucuya gönderiyorum
    try:
        while True:
            yazilan = input()

            if not yazilan.strip():
                continue             # boş mesaj gönderilmez

            try:
                soket.sendto(yazilan.encode("utf-8"), sunucu_adresi)
            except OSError:
                print("[HATA] Mesaj gonderilemedi.")
                break

            # Kullanıcı ayrılmak istedi mi kontrol ediyorum
            if yazilan.strip() == "Gorusuruz":
                # Sunucudan onay bekliyorum
                soket.settimeout(2.0)
                try:
                    onay, _ = soket.recvfrom(PAKET_BOYUTU)
                    print(onay.decode("utf-8").strip())
                except socket.timeout:
                    pass             # onay gelmese de çıkıyorum
                finally:
                    soket.settimeout(None)
                print("[BILGI] Sohbet odasından ayrıldınız.")
                break                # döngüden çık

    except (KeyboardInterrupt, EOFError):
        # Ctrl+C ile çıkılırsa sunucuya Gorusuruz gönderiyorum
        print("\n[BILGI] Cikis yapiliyor...")
        try:
            soket.sendto("Gorusuruz".encode("utf-8"), sunucu_adresi)
            # Sunucunun paketi işlemesi için kısa bir süre bekliyorum
            soket.settimeout(2.0)
            try:
                onay, _ = soket.recvfrom(PAKET_BOYUTU)
                print(onay.decode("utf-8").strip())
            except socket.timeout:
                pass
            finally:
                soket.settimeout(None)
        except OSError:
            pass

    finally:
        soket.close()                # soketi kapatıyorum


# Programı buradan başlatıyorum
if __name__ == "__main__":
    baglan_ve_mesajlas()
