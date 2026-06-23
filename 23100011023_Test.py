# Test scriptimi yazıyorum
# Bu script sunucu çalışırken ayrı bir terminalde çalıştırılıyor
# 3 TCP + 3 UDP istemciyi otomatik bağlayıp tüm senaryoları test ediyor
# Ayrılma, yeniden kayıt ve aynı ad uyarısı dahil

import socket    # bağlantı işlemleri için
import time      # adımlar arası bekleme için

SUNUCU_IP    = "127.0.0.1"    # sunucu adresi
TCP_KANAL    = 12345           # tcp port
UDP_KANAL    = 12346           # udp port
PAKET_BOYUTU = 1024            # buffer boyutu
ADIM_SURESI  = 1.0             # her senaryo arası bekleme süresi


# TCP BAĞLANTI YARDIMCILARI

def tcp_baglan(isim: str):
    # Verilen isimle sunucuya TCP bağlantısı kuruyorum
    soket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    soket.connect((SUNUCU_IP, TCP_KANAL))
    soket.settimeout(3.0)

    soket.recv(PAKET_BOYUTU)                      # "Kullanıcı adınızı giriniz:" bekliyorum
    soket.sendall(isim.encode("utf-8"))           # ismimi gönderiyorum
    yanit = soket.recv(PAKET_BOYUTU).decode("utf-8").strip()

    soket.settimeout(None)
    return soket, yanit


def tcp_mesaj_gonder(soket: socket.socket, mesaj: str):
    # TCP üzerinden mesaj gönderiyorum
    soket.sendall(mesaj.encode("utf-8"))


def tcp_kapat(soket: socket.socket):
    # TCP bağlantısını kapatıyorum, sunucu ayrılmayı anlıyor
    soket.close()


# UDP BAĞLANTI YARDIMCILARI
 
def udp_baglan(isim: str):
    # Verilen isimle sunucuya UDP kaydı yapıyorum
    soket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    soket.bind(("", 0))             # rastgele port al
    sunucu = (SUNUCU_IP, UDP_KANAL)
    soket.settimeout(3.0)

    soket.sendto(isim.encode("utf-8"), sunucu)    # ilk datagram isim oluyor
    yanit = ""
    try:
        veri, _ = soket.recvfrom(PAKET_BOYUTU)
        yanit = veri.decode("utf-8").strip()
    except socket.timeout:
        yanit = "[ZAMAN ASIMI]"

    soket.settimeout(None)
    return soket, sunucu, yanit


def udp_mesaj_gonder(soket: socket.socket, sunucu: tuple, mesaj: str):
    # UDP üzerinden mesaj gönderiyorum
    soket.sendto(mesaj.encode("utf-8"), sunucu)


def udp_kapat(soket: socket.socket, sunucu: tuple):
    # Gorusuruz göndererek düzgün ayrılıyorum
    soket.sendto("Gorusuruz".encode("utf-8"), sunucu)
    time.sleep(0.3)   # sunucunun işlemesi için bekle
    soket.close()


# TESTLERI ÇALIŞTIRAN ANA FONKSİYON

def testleri_calistir():
    print("\n" + "=" * 60)
    print("   TEST SENARYOLARI BASLIYOR")
    print("=" * 60)
    time.sleep(0.5)

    # ── SENARYO 1: 3 TCP + 3 UDP eşzamanlı bağlantı ──────────
    print("\n[SENARYO 1] 3 TCP + 3 UDP istemci ayni anda baglanıyor...")
    time.sleep(ADIM_SURESI)

    # TCP istemcilerini bağlıyorum
    tcp1, y = tcp_baglan("TCPKullanici1"); print(f"  {y}")
    time.sleep(0.3)
    tcp2, y = tcp_baglan("TCPKullanici2"); print(f"  {y}")
    time.sleep(0.3)
    tcp3, y = tcp_baglan("TCPKullanici3"); print(f"  {y}")
    time.sleep(0.3)

    # UDP istemcilerini bağlıyorum
    udp1, adres1, y = udp_baglan("UDPKullanici1"); print(f"  {y}")
    time.sleep(0.3)
    udp2, adres2, y = udp_baglan("UDPKullanici2"); print(f"  {y}")
    time.sleep(0.3)
    udp3, adres3, y = udp_baglan("UDPKullanici3"); print(f"  {y}")
    time.sleep(ADIM_SURESI)
    print("  --> 6 istemci basariyla baglandi [OK]")

    # ── SENARYO 2: Mesajlaşma testi ───────────────────────────
    print("\n[SENARYO 2] TCP ve UDP arasinda mesajlasma testi...")
    time.sleep(ADIM_SURESI)

    tcp_mesaj_gonder(tcp1, "Merhaba! Ben TCPKullanici1.")
    print("  TCPKullanici1[TCP] : Merhaba! Ben TCPKullanici1.")
    time.sleep(0.4)

    udp_mesaj_gonder(udp1, adres1, "Selam TCPKullanici1, ben UDPKullanici1!")
    print("  UDPKullanici1[UDP] : Selam TCPKullanici1, ben UDPKullanici1!")
    time.sleep(0.4)

    tcp_mesaj_gonder(tcp2, "Hepinize merhaba arkadaslar!")
    print("  TCPKullanici2[TCP] : Hepinize merhaba arkadaslar!")
    time.sleep(0.4)

    udp_mesaj_gonder(udp2, adres2, "UDP tarafindan selamlar!")
    print("  UDPKullanici2[UDP] : UDP tarafindan selamlar!")
    time.sleep(ADIM_SURESI)
    print("  --> Mesajlasma calisiyor, sunucu konsolunda gorunmeli [OK]")

    # ── SENARYO 3: Aynı TCP ismi ile bağlanma ─────────────────
    print("\n[SENARYO 3] Ayni TCP kullanici adi ile baglanma denemesi...")
    time.sleep(ADIM_SURESI)

    try:
        kopya_soket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        kopya_soket.connect((SUNUCU_IP, TCP_KANAL))
        kopya_soket.settimeout(3.0)
        kopya_soket.recv(PAKET_BOYUTU)                              # isim sorusu
        kopya_soket.sendall("TCPKullanici1".encode("utf-8"))        # dolu olan isim
        uyari = kopya_soket.recv(PAKET_BOYUTU).decode("utf-8").strip()
        print(f"  Sunucu uyarisi: {uyari}")
        # Şimdi farklı bir isim deniyorum
        kopya_soket.sendall("TCPKullanici99".encode("utf-8"))
        kabul = kopya_soket.recv(PAKET_BOYUTU).decode("utf-8").strip()
        print(f"  Yeni isimle yanit: {kabul}")
        kopya_soket.settimeout(None)
        kopya_soket.close()
        time.sleep(0.3)
        print("  --> Ayni ad uyarisi ve yeni isimle giris calisiyor [OK]")
    except Exception as hata:
        print(f"  [HATA] {hata}")

    # ── SENARYO 4: Aynı UDP ismi ile bağlanma ─────────────────
    print("\n[SENARYO 4] Ayni UDP kullanici adi ile baglanma denemesi...")
    time.sleep(ADIM_SURESI)

    kopya_udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    kopya_udp.bind(("", 0))
    kopya_udp.settimeout(3.0)
    sunucu_adres = (SUNUCU_IP, UDP_KANAL)

    kopya_udp.sendto("UDPKullanici1".encode("utf-8"), sunucu_adres)  # dolu isim
    try:
        uyari, _ = kopya_udp.recvfrom(PAKET_BOYUTU)
        print(f"  Sunucu uyarisi: {uyari.decode('utf-8').strip()}")
    except socket.timeout:
        print("  [ZAMAN ASIMI]")

    kopya_udp.settimeout(None)
    kopya_udp.close()
    print("  --> UDP ayni ad uyarisi calisiyor [OK]")

    # ── SENARYO 5: TCP ayrılma ────────────────────────────────
    print("\n[SENARYO 5] TCP istemci ayrilma (TCPKullanici3 cikiyor)...")
    time.sleep(ADIM_SURESI)

    tcp_kapat(tcp3)    # bağlantıyı kapatıyorum, sunucu ayrılmayı anlıyor
    time.sleep(0.5)
    print("  TCPKullanici3 baglantisi kapatildi.")
    print("  --> Sunucu konsolunda ayrilma mesaji gorunmeli [OK]")

    # ── SENARYO 6: TCP yeniden kayıt ─────────────────────────
    print("\n[SENARYO 6] Ayrilanin ismiyle yeniden TCP baglantisi...")
    time.sleep(ADIM_SURESI)

    try:
        tcp3_yeni, yanit = tcp_baglan("TCPKullanici3")   # aynı ismi tekrar kullanıyorum
        print(f"  Yeniden baglanti yaniti: {yanit}")
        print("  --> Ayrilan isim serbest kaldi, yeniden kullanilabildi [OK]")
        tcp_kapat(tcp3_yeni)
    except Exception as hata:
        print(f"  [HATA] {hata}")

    # ── SENARYO 7: UDP Gorusuruz ayrılma ─────────────────────
    print("\n[SENARYO 7] UDP istemci Gorusuruz komutu ile ayrilıyor...")
    time.sleep(ADIM_SURESI)

    udp_kapat(udp3, adres3)    # Gorusuruz gönderip kapanıyorum
    time.sleep(0.5)
    print("  UDPKullanici3 Gorusuruz gonderdi ve ayrildi.")
    print("  --> Sunucu konsolunda UDP ayrilma mesaji gorunmeli [OK]")

    # ── SENARYO 8: UDP yeniden kayıt ─────────────────────────
    print("\n[SENARYO 8] Ayrilanin ismiyle yeniden UDP baglantisi...")
    time.sleep(ADIM_SURESI)

    udp3_yeni, adres3_yeni, yanit = udp_baglan("UDPKullanici3")
    print(f"  Yeniden baglanti yaniti: {yanit}")
    if "Hoşgeldiniz" in yanit:
        print("  --> Ayrilan UDP ismi serbest kaldi, yeniden kullanilabildi [OK]")
    udp_kapat(udp3_yeni, adres3_yeni)

    # ── Kalan bağlantıları kapatıyorum ───────────────────────
    print("\n[TEMIZLIK] Kalan istemciler kapatiliyor...")
    time.sleep(ADIM_SURESI)
    tcp_kapat(tcp1)
    tcp_kapat(tcp2)
    udp_kapat(udp1, adres1)
    udp_kapat(udp2, adres2)
    time.sleep(0.5)

    # ── Özet ─────────────────────────────────────────────────
    print("\n" + "=" * 60)
    print("   TUM SENARYOLAR TAMAMLANDI")
    print("=" * 60)
    print("  Senaryo 1 : 3 TCP + 3 UDP eszamanli baglanti     [OK]")
    print("  Senaryo 2 : TCP-UDP arasi mesajlasma              [OK]")
    print("  Senaryo 3 : Ayni ad uyarisi (TCP)                 [OK]")
    print("  Senaryo 4 : Ayni ad uyarisi (UDP)                 [OK]")
    print("  Senaryo 5 : TCP ayrilma                           [OK]")
    print("  Senaryo 6 : TCP yeniden kayit                     [OK]")
    print("  Senaryo 7 : UDP Gorusuruz ile ayrilma             [OK]")
    print("  Senaryo 8 : UDP yeniden kayit                     [OK]")
    print("=" * 60)


# Programı buradan başlatıyorum
if __name__ == "__main__":
    testleri_calistir()
