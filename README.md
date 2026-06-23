# BIL302 - Bilgisayar Ağları | Ödev 4
## TCP & UDP Tabanlı Çok Kullanıcılı Sohbet Odası

**Öğrenci No:** 23100011023  
**Ders:** BIL302 Bilgisayar Ağları  
**Konu:** Soket Programlama — Eşzamanlı TCP & UDP Mesaj Odası

---

##  Dosyalar

| Dosya | Açıklama |
|---|---|
| `23100011023_Server.py` | Sunucu — TCP ve UDP bağlantılarını eşzamanlı yönetir |
| `23100011023_ClientTCP.py` | TCP istemcisi |
| `23100011023_ClientUDP.py` | UDP istemcisi |
| `23100011023_Test.py` | Otomatik test scripti (8 senaryo) |

---
##  Gereksinimler

- Python 3.x
- Ekstra kütüphane gerekmez (yalnızca `socket` ve `threading`)

---

##  Çalıştırma

### Adım 1 — Sunucuyu başlat
```bash
python 23100011023_Server.py
```
Sunucu başladığında şu çıktıyı görürsünüz:
```
==================================================
          SOHBET SUNUCUSU BAŞLADI
==================================================
  TCP  -> 127.0.0.1:12345
  UDP  -> 127.0.0.1:12346
==================================================
```

### Adım 2 — TCP İstemci bağla (yeni terminal)
```bash
python 23100011023_ClientTCP.py
```
- `Kullanıcı adınızı giriniz:` sorusuna adınızı yazın
- Bağlantı sonrası `Hoşgeldiniz UserName, [TCP] ile bağlısınız!` mesajı görünür
- Mesaj yazmaya başlayabilirsiniz
- Çıkmak için terminali kapatın veya `Ctrl+C` basın

### Adım 3 — UDP İstemci bağla (yeni terminal)
```bash
python 23100011023_ClientUDP.py
```
- `Kullanıcı adınızı giriniz:` sorusuna adınızı yazın
- Bağlantı sonrası `Hoşgeldiniz UserName, [UDP] ile bağlısınız!` mesajı görünür
- Mesaj yazmaya başlayabilirsiniz
- **Çıkmak için:** `Gorusuruz` yazıp Enter'a basın (tam bu şekilde, büyük/küçük harf değişmemeli)

---

##  Kullanım Kuralları

### Kullanıcı Adı
- Sunucuya ilk bağlandığınızda sadece kullanıcı adı sorulur
- Kullanıcı adları büyük/küçük harf duyarsız şekilde benzersiz olmalıdır
- `User1` ve `user1` aynı sayılır
- TCP ve UDP kullanıcıları aynı isim havuzunu paylaşır
- Aynı isim alınmışsa uyarı verilir, farklı bir ad girilmesi istenir

### Mesajlaşma
- Mesajlar şu formatta iletilir: `KullaniciAdi[TCP] : mesaj`
- Gönderen kişi kendi mesajını görmez
- Boş mesaj (sadece Enter) gönderilmez

### UDP Çıkış Komutu
```
Gorusuruz
```
>  Tam bu şekilde yazılmalıdır. Büyük/küçük harf, boşluk veya ekstra karakter olmamalıdır.

### TCP Çıkış
Terminali kapatmak veya `Ctrl+C` basmak yeterlidir.

---

##  Otomatik Test

Sunucu çalışırken ayrı bir terminalde:
```bash
python 23100011023_Test.py
```

Bu script otomatik olarak şu senaryoları test eder:

| # | Senaryo |
|---|---|
| 1 | 3 TCP + 3 UDP istemci eşzamanlı bağlantı |
| 2 | TCP ↔ UDP arası mesajlaşma |
| 3 | Aynı kullanıcı adı uyarısı (TCP) |
| 4 | Aynı kullanıcı adı uyarısı (UDP) |
| 5 | TCP istemci ayrılma |
| 6 | Ayrılan TCP ismiyle yeniden kayıt |
| 7 | UDP "Gorusuruz" ile ayrılma |
| 8 | Ayrılan UDP ismiyle yeniden kayıt |

---

##  Sistem Mimarisi

```
                    ┌─────────────────────────┐
                    │         SUNUCU          │
                    │                         │
  TCP:12345 ───────►│  TCP Kabul Thread       │
                    │  ┌─────────────────┐    │
                    │  │ Her TCP bağlantı│    │
                    │  │ için ayrı thread│    │
                    │  └─────────────────┘    │
                    │                         │
  UDP:12346 ───────►│  UDP Dinleyici Thread   │
                    │  (tek thread, tüm UDP)  │
                    │                         │
                    │  Ortak: tcp_clients     │
                    │          udp_clients    │
                    │          registered_    │
                    │          names (Lock)   │
                    └─────────────────────────┘
                            │ broadcast
                   ┌────────┴────────┐
              TCP istemciler    UDP istemciler
```

### Thread Yapısı
- **Ana thread:** TCP bağlantılarını kabul eder
- **Her TCP bağlantısı:** Ayrı bir thread ile yönetilir
- **UDP:** Tek bir dinleyici thread tüm datagramları işler
- **Thread-safety:** `threading.Lock()` ile tüm paylaşımlı veriler korunur

---

##  Teknik Detaylar

| Parametre | Değer |
|---|---|
| Host | `127.0.0.1` |
| TCP Port | `12345` |
| UDP Port | `12346` |
| Buffer Size | `1024 byte` |
| Dil | Python 3 |
| Modüller | `socket`, `threading` |
