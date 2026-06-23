# TCP istemci kodumu yazıyorum
# Sunucuya TCP protokolü üzerinden bağlanacak
# Aynı anda hem mesaj gönderip hem de gelen mesajları okuyabilmek için thread kullanıyorum

import socket       # ağ bağlantısı için
import threading    # aynı anda gönderme ve alma yapabilmek için
import sys          # programı sonlandırmak için

# Bağlantı ayarları
SUNUCU_IP    = "127.0.0.1"    # sunucu adresi
TCP_KANAL    = 12345           # sunucunun dinlediği TCP portu
PAKET_BOYUTU = 1024            # tek seferde okunacak maksimum veri

# SUNUCUDAN GELEN MESAJLARI OKUYAN FONKSİYON
# Bu fonksiyon arka planda ayrı bir thread'de çalışıyor

def sunucudan_oku(baglanti: socket.socket):
    # Sürekli döngüde sunucudan gelen mesajları bekliyorum
    while True:
        try:
            gelen_veri = baglanti.recv(PAKET_BOYUTU)
            if not gelen_veri:
                # Boş veri geldi demek bağlantı koptu
                print("\n[BILGI] Sunucu baglantisi kapandi.")
                break
            # Gelen mesajı ekrana basıyorum
            print(gelen_veri.decode("utf-8"), end="", flush=True)
        except (ConnectionResetError, OSError):
            # Beklenmedik bir bağlantı hatası oluştu
            print("\n[BILGI] Sunucu ile baglanti kesildi.")
            break

    # Thread bitince programı tamamen kapatıyorum
    sys.exit(0)


# ANA FONKSİYON


def baglan_ve_mesajlas():
    # TCP soketi oluşturuyorum
    baglanti = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        # Sunucuya bağlanmayı deniyorum
        baglanti.connect((SUNUCU_IP, TCP_KANAL))
    except ConnectionRefusedError:
        # Sunucu çalışmıyorsa bağlantı reddedilir
        print("[HATA] Sunucuya ulasilamadi. Once sunucuyu calistirin.")
        return

    print(f"[TCP ISTEMCI] Sunucuya baglandim ({SUNUCU_IP}:{TCP_KANAL})")

    # Sunucudan gelen mesajları okuyacak arka plan thread'ini başlatıyorum
    okuma_threadi = threading.Thread(
        target=sunucudan_oku,
        args=(baglanti,),
        daemon=True          # ana program kapanınca bu da kapansın
    )
    okuma_threadi.start()

    # Kullanıcıdan mesaj alıp sunucuya gönderiyorum
    try:
        while True:
            yazilan = input()            # kullanıcının yazdığını alıyorum
            try:
                baglanti.sendall(yazilan.encode("utf-8"))   # sunucuya gönder
            except (BrokenPipeError, OSError):
                # Bağlantı kopmuşsa gönderim başarısız olur
                print("[HATA] Mesaj gonderilemedi, baglanti yok.")
                break

    except (KeyboardInterrupt, EOFError):
        # Kullanıcı Ctrl+C'ye bastı
        print("\n[BILGI] Cikis yapiliyor...")
    finally:
        baglanti.close()     # soketi temiz şekilde kapatıyorum


# Programı buradan başlatıyorum
if __name__ == "__main__":
    baglan_ve_mesajlas()
