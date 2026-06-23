# Sunucu tarafı kodumu buraya yazıyorum
# Hem TCP hem UDP bağlantılarını aynı anda dinleyecek
# Her istemci için ayrı thread açacağım böylece birbirini bloke etmeyecek

import socket       # soket işlemleri için
import threading    # eş zamanlı çalışma için thread kütüphanesi

# Bağlantı ayarlarımı burada tanımlıyorum
SUNUCU_ADRESI = "127.0.0.1"          # localhost kullanıyorum
TCP_KANAL     = 12345                  # TCP için belirlenen port numarası
UDP_KANAL     = 12346                  # UDP için belirlenen port numarası
PAKET_BOYUTU  = 1024                   # her seferinde 1024 byte okuyacağım

# Tüm istemcilerin paylaşacağı ortak veri yapıları
# Birden fazla thread aynı anda erişeceği için kilit kullanıyorum
erisim_kilidi = threading.Lock()       # race condition olmaması için kilit

bagli_tcp_istemciler = {}              # tcp bağlı kullanıcılar -> { isim: soket }
bagli_udp_istemciler = {}             # udp bağlı kullanıcılar -> { isim: (ip, port) }
kayitli_isimler      = set()          # alınmış isimleri tutuyorum, küçük harfe çevirip saklıyorum

udp_soket_global = None               # udp soketini global tutmam gerekiyor broadcast için

# YARDIMCI FONKSİYONLAR

def isim_dolu_mu(gelen_isim: str) -> bool:
    # Büyük küçük harf fark etmeden ismin daha önce alınıp alınmadığını kontrol ediyorum
    # Bu fonksiyon çağrılmadan önce kilit alınmış olmalı
    return gelen_isim.lower() in kayitli_isimler


def kullanici_sil(silinecek_isim: str):
    # Kullanıcıyı tüm listelerden kaldırıyorum
    # Bu fonksiyon kilit alınmış bağlamda çağrılıyor
    bagli_tcp_istemciler.pop(silinecek_isim, None)   # tcp listesinden çıkar
    bagli_udp_istemciler.pop(silinecek_isim, None)   # udp listesinden çıkar
    kayitli_isimler.discard(silinecek_isim.lower())  # isim havuzundan sil


def herkese_gonder(mesaj: str, gonderen_isim: str = None):
    # Mesajı gönderen hariç odadaki herkese iletiyorum
    # Hem TCP hem UDP istemcilerine aynı anda gönderiyorum
    # Sunucu ekranına da yazdırıyorum
    print(mesaj)                         # sunucu konsolunda görünsün
    kodlanmis = mesaj.encode("utf-8")    # string'i byte'a çeviriyorum

    with erisim_kilidi:
        # Önce TCP istemcilerine gönderiyorum
        kopuk_olanlar = []
        for isim, soket in bagli_tcp_istemciler.items():
            if isim == gonderen_isim:
                continue                 # gönderene geri yansıtmıyorum
            try:
                soket.sendall(kodlanmis)
            except Exception:
                kopuk_olanlar.append(isim)   # bağlantısı kopmuş, listeye al

        # Kopuk TCP bağlantılarını temizliyorum
        for isim in kopuk_olanlar:
            kullanici_sil(isim)

        # Şimdi UDP istemcilerine gönderiyorum
        for isim, adres in list(bagli_udp_istemciler.items()):
            if isim == gonderen_isim:
                continue                 # gönderene yansıtma
            try:
                udp_soket_global.sendto(kodlanmis, adres)
            except Exception:
                pass                     # udp bağlantısız protokol, hata sessizce geçilir


def kullanici_cikis_yap(isim: str, protokol: str):
    # Kullanıcıyı listeden silip odaya ayrılma mesajı gönderiyorum
    with erisim_kilidi:
        kullanici_sil(isim)              # önce listeden kaldır
    # Diğer kullanıcılara haber ver
    herkese_gonder(f"{isim} - [{protokol}] sohbet odasından ayrıldı")


# TCP İSTEMCİ THREAD FONKSİYONU
# Her TCP bağlantısı için ayrı thread açılıyor

def tcp_istemci_isle(baglanti: socket.socket, adres):
    # Bu fonksiyon her TCP istemcisi için ayrı thread'de çalışıyor
    kullanici_ismi = None
    try:
        # İlk iş kullanıcı adını almak
        baglanti.sendall("Kullanıcı adınızı giriniz: ".encode("utf-8"))

        while True:
            # İstemciden veri bekliyorum
            gelen = baglanti.recv(PAKET_BOYUTU)
            if not gelen:
                return                   # bağlantı kesildi, çık

            aday_isim = gelen.decode("utf-8").strip()

            if not aday_isim:
                # Boş isim girilmiş, tekrar sormam lazım
                baglanti.sendall("Kullanıcı adı boş bırakılamaz, tekrar giriniz: ".encode("utf-8"))
                continue

            with erisim_kilidi:
                if isim_dolu_mu(aday_isim):
                    # Bu isim zaten kullanımda, uyarı gönder
                    baglanti.sendall(
                        "Bu kullanıcı zaten sohbet odasında, "
                        "lütfen başka bir kullanıcı adı giriniz!\n".encode("utf-8")
                    )
                    continue             # tekrar dene

                # İsim uygun, kaydediyorum
                kullanici_ismi = aday_isim
                bagli_tcp_istemciler[kullanici_ismi] = baglanti
                kayitli_isimler.add(kullanici_ismi.lower())

            # Sadece bu istemciye hoş geldin mesajı gönderiyorum
            baglanti.sendall(
                f"Hoşgeldiniz {kullanici_ismi}, [TCP] ile bağlısınız!\n".encode("utf-8")
            )
            # Odadaki herkese katılım duyurusu yapıyorum
            herkese_gonder(f"{kullanici_ismi} - [TCP] ile sohbet odasına katıldı.")
            break                        # isim alındı, mesaj döngüsüne geç

        # Ana mesajlaşma döngüsü
        while True:
            gelen = baglanti.recv(PAKET_BOYUTU)
            if not gelen:
                break                    # bağlantı kapandı

            mesaj = gelen.decode("utf-8").strip()
            if not mesaj:
                continue                 # boş mesajı yayınlamıyorum

            # Mesajı formatlayıp herkese gönderiyorum
            herkese_gonder(f"{kullanici_ismi}[TCP] : {mesaj}", gonderen_isim=kullanici_ismi)

    except (ConnectionResetError, BrokenPipeError, OSError):
        pass                             # beklenmedik kopukluk, sorun değil
    finally:
        # Her durumda kullanıcıyı temizle ve ayrılma duyurusu yap
        if kullanici_ismi:
            kullanici_cikis_yap(kullanici_ismi, "TCP")
        try:
            baglanti.close()             # soketi kapat
        except Exception:
            pass


# UDP DİNLEYİCİ THREAD FONKSİYONU
# Tüm UDP datagramlarını tek bir thread yönetiyor

def udp_dinle():
    # Sonsuz döngüyle UDP paketlerini bekliyorum
    while True:
        try:
            veri, adres = udp_soket_global.recvfrom(PAKET_BOYUTU)
        except OSError:
            break                        # soket kapandı, döngüden çık

        mesaj = veri.decode("utf-8").strip()
        if not mesaj:
            continue                     # boş paket gelmiş, atla

        # Bu adresten daha önce kayıt olmuş biri var mı kontrol ediyorum
        gonder_isim = None
        with erisim_kilidi:
            for isim, kayitli_adres in list(bagli_udp_istemciler.items()):
                if kayitli_adres == adres:
                    gonder_isim = isim
                    break

        # Kayıtsız kullanıcı → ilk gelen mesaj kullanıcı adı sayılıyor
        if gonder_isim is None:
            aday_isim = mesaj            # ilk datagram isim olarak kabul ediliyor

            with erisim_kilidi:
                if isim_dolu_mu(aday_isim):
                    # İsim dolu, uyarı gönderiyorum, adres hâlâ kayıtsız kalıyor
                    udp_soket_global.sendto(
                        "Bu kullanıcı zaten sohbet odasında, "
                        "lütfen başka bir kullanıcı adı giriniz!\n".encode("utf-8"),
                        adres
                    )
                    continue             # tekrar deneyebilir

                # İsim uygun, kaydediyorum
                gonder_isim = aday_isim
                bagli_udp_istemciler[gonder_isim] = adres
                kayitli_isimler.add(gonder_isim.lower())

            # Sadece bu istemciye hoş geldin mesajı
            udp_soket_global.sendto(
                f"Hoşgeldiniz {gonder_isim}, [UDP] ile bağlısınız!\n".encode("utf-8"),
                adres
            )
            # Odaya katılım duyurusu
            herkese_gonder(f"{gonder_isim} - [UDP] ile sohbet odasına katıldı.")
            continue

        # Kayıtlı kullanıcıdan gelen mesajları işliyorum

        if mesaj == "Gorusuruz":
            # Tam eşleşme olmalı, büyük küçük harf duyarlı
            # Bu özel komut sohbet mesajı olarak yayınlanmıyor
            kullanici_cikis_yap(gonder_isim, "UDP")
            try:
                udp_soket_global.sendto("Görüşürüz!\n".encode("utf-8"), adres)
            except Exception:
                pass
            continue

        if not mesaj:
            continue                     # boş mesaj yayınlanmaz

        # Normal mesajı formatlayıp herkese gönderiyorum
        herkese_gonder(f"{gonder_isim}[UDP] : {mesaj}", gonderen_isim=gonder_isim)


# ANA FONKSİYON — sunucuyu başlatıyorum

def sunucuyu_baslat():
    global udp_soket_global

    # TCP soketini oluşturuyorum ve porta bağlıyorum
    tcp_soket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    tcp_soket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # portu hemen tekrar kullanabileyim
    tcp_soket.bind((SUNUCU_ADRESI, TCP_KANAL))
    tcp_soket.listen(20)               # aynı anda 20 bekleme kuyruğu

    # UDP soketini oluşturuyorum ve porta bağlıyorum
    udp_soket_global = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp_soket_global.bind((SUNUCU_ADRESI, UDP_KANAL))

    print("=" * 52)
    print("        SOHBET SUNUCUSU CALISIYOR")
    print("=" * 52)
    print(f"  TCP  ->  {SUNUCU_ADRESI}:{TCP_KANAL}")
    print(f"  UDP  ->  {SUNUCU_ADRESI}:{UDP_KANAL}")
    print("=" * 52)

    # UDP dinleyici thread'ini başlatıyorum (arka planda çalışacak)
    udp_thread = threading.Thread(target=udp_dinle, daemon=True)
    udp_thread.start()

    # TCP bağlantılarını sonsuz döngüde kabul ediyorum
    try:
        while True:
            baglanti, adres = tcp_soket.accept()
            print(f"[SUNUCU] Yeni TCP baglantisi geldi: {adres}")

            # Her TCP istemcisi için ayrı bir thread açıyorum
            yeni_thread = threading.Thread(
                target=tcp_istemci_isle,
                args=(baglanti, adres),
                daemon=True
            )
            yeni_thread.start()

    except KeyboardInterrupt:
        print("\n[SUNUCU] Sunucu kapatiliyor...")
    finally:
        tcp_soket.close()
        udp_soket_global.close()


# Programı buradan başlatıyorum
if __name__ == "__main__":
    sunucuyu_baslat()
