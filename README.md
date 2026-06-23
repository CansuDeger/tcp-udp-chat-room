# 💬 TCP & UDP Chat Room

Python ile sıfırdan yazılmış, çok kullanıcılı ve çift protokollü bir sohbet odası uygulaması. Tek bir sunucu üzerinde **TCP** ve **UDP** istemcileri aynı anda bağlanabilir ve protokol farkı gözetmeksizin birbirlerinin mesajlarını gerçek zamanlı olarak görebilir.

## ✨ Özellikler

- **Çift protokol desteği:** TCP ve UDP istemcileri aynı odada, aynı anda mesajlaşabilir
- **Eşzamanlı bağlantı yönetimi:** Her TCP istemcisi için ayrı thread; UDP datagramları için tek dinleyici thread
- **Thread-safe broadcast:** `threading.Lock()` ile korunan paylaşımlı veri yapıları — race condition yok
- **Kullanıcı adı benzersizliği:** TCP ve UDP aynı isim havuzunu paylaşır, büyük/küçük harf duyarsız kontrol
- **Graceful ayrılma:** TCP bağlantı kapanmasıyla, UDP ise `Gorusuruz` komutuyla — her iki durumda da odaya bildirim gönderilir
- **Yeniden kayıt desteği:** Ayrılan kullanıcının adı havuzdan silinir, yeni biri aynı adı alabilir
- **Otomatik test scripti:** 8 farklı senaryoyu elle müdahale gerektirmeden otomatik olarak doğrular

## 📁 Dosya Yapısı

```
├── 23100011023_Server.py       # Sunucu — TCP ve UDP bağlantılarını eşzamanlı yönetir
├── 23100011023_ClientTCP.py    # TCP istemcisi — thread'li gönderme/alma
├── 23100011023_ClientUDP.py    # UDP istemcisi — datagram tabanlı, Gorusuruz ile çıkış
└── 23100011023_Test.py          # Otomatik test scripti (8 senaryo, 3 TCP + 3 UDP)
```

## 🧱 Sistem Mimarisi

```
                    ┌──────────────────────────────┐
                    │           SUNUCU             │
                    │                              │
  TCP:12345 ───────►│  Ana Thread                  │
                    │  └─ Her TCP bağlantısı için  │
                    │     ayrı worker thread        │
                    │                              │
  UDP:12346 ───────►│  UDP Dinleyici Thread        │
                    │  (tüm datagramlar tek thread) │
                    │                              │
                    │  Paylaşımlı (Lock korumalı): │
                    │  • tcp_clients  { ad: soket }│
                    │  • udp_clients  { ad: adres }│
                    │  • registered_names  (set)   │
                    └──────────────┬───────────────┘
                                   │ broadcast
                      ┌────────────┴────────────┐
                 TCP istemciler           UDP istemciler
```

### Thread yapısı

| Thread | Görevi |
|---|---|
| Ana thread | TCP bağlantılarını kabul eder (`accept` döngüsü) |
| TCP worker thread | Her bağlantı için ayrı thread — kayıt + mesajlaşma |
| UDP dinleyici thread | Tüm UDP datagramlarını tek thread üzerinden işler |

## 🚀 Kurulum ve Çalıştırma

Python 3.x dışında ek bağımlılık yoktur — yalnızca standart kütüphane kullanılmıştır (`socket`, `threading`).

### 1. Sunucuyu başlat

```bash
python 23100011023_Server.py
```

Başarılı çıktı:
```
====================================================
          SOHBET SUNUCUSU CALISIYOR
====================================================
  TCP  ->  127.0.0.1:12345
  UDP  ->  127.0.0.1:12346
====================================================
```

### 2. TCP istemcisi bağla (yeni terminal)

```bash
python 23100011023_ClientTCP.py
```

- Sunucu kullanıcı adını sorar
- Kabul sonrası: `Hoşgeldiniz <Ad>, [TCP] ile bağlısınız!`
- Mesaj yazmaya başlayabilirsiniz
- Çıkmak için: terminali kapatın veya `Ctrl+C`

### 3. UDP istemcisi bağla (yeni terminal)

```bash
python 23100011023_ClientUDP.py
```

- İlk gönderilen datagram kullanıcı adı olarak alınır
- Kabul sonrası: `Hoşgeldiniz <Ad>, [UDP] ile bağlısınız!`
- Çıkmak için: `Gorusuruz` yazıp Enter (tam eşleşme — büyük/küçük harf değişmemeli)

## 🔌 Protokol Detayları

### Bağlantı akışı

**TCP:**
```
İstemci                          Sunucu
   │── connect ──────────────────►│
   │◄─ "Kullanıcı adınızı giriniz"─│
   │── "Ahmet" ─────────────────►│
   │◄─ "Hoşgeldiniz Ahmet [TCP]" ─│
   │── "Merhaba!" ───────────────►│  → broadcast → diğer tüm istemciler
```

**UDP:**
```
İstemci                          Sunucu
   │── "Ayşe" (ilk datagram) ───►│  ← kullanıcı adı olarak yorumlanır
   │◄─ "Hoşgeldiniz Ayşe [UDP]" ─│
   │── "Selam!" ────────────────►│  → broadcast → diğer tüm istemciler
   │── "Gorusuruz" ─────────────►│  ← özel çıkış komutu
   │◄─ "Görüşürüz!" ─────────────│
```

### Mesaj formatı

```
KullaniciAdi[TCP] : Mesaj içeriği
KullaniciAdi[UDP] : Mesaj içeriği
```

### Katılma / ayrılma bildirimleri

```
Ahmet - [TCP] ile sohbet odasına katıldı.
Ayşe  - [UDP] ile sohbet odasına katıldı.
Ahmet - [TCP] sohbet odasından ayrıldı.
```

## 🧪 Otomatik Test

Sunucu çalışırken ayrı bir terminalde:

```bash
python 23100011023_Test.py
```

| # | Senaryo | Doğrulanan davranış |
|---|---|---|
| 1 | 3 TCP + 3 UDP eşzamanlı bağlantı | Thread-safe çoklu istemci kabul |
| 2 | TCP ↔ UDP arası mesajlaşma | Cross-protocol broadcast |
| 3 | Aynı ad uyarısı (TCP) | İsim havuzu kontrolü, tekrar deneme |
| 4 | Aynı ad uyarısı (UDP) | UDP için aynı benzersizlik kuralı |
| 5 | TCP istemci ayrılma | Bağlantı kapanması ile algılama |
| 6 | Ayrılan TCP adıyla yeniden kayıt | İsmin havuzdan silinmesi |
| 7 | UDP `Gorusuruz` ile ayrılma | Özel çıkış komutu işleme |
| 8 | Ayrılan UDP adıyla yeniden kayıt | UDP için isim serbest bırakma |

## ⚙️ Teknik Parametreler

| Parametre | Değer |
|---|---|
| Host | `127.0.0.1` |
| TCP Port | `12345` |
| UDP Port | `12346` |
| Buffer | `1024 byte` |
| Dil | Python 3 |
| Dış bağımlılık | Yok |

## 📌 Notlar

- Bu proje BIL302 Bilgisayar Ağları dersi kapsamında geliştirilmiştir
- UDP bağlantısız bir protokol olduğundan, `Gorusuruz` komutu gönderilmeden beklenmedik şekilde kapanan bir istemcinin adı havuzda kalmaya devam eder — bu, UDP'nin doğasından kaynaklanan bilinen bir sınırlılıktır
- Sunucu yalnızca localhost (`127.0.0.1`) üzerinde çalışır; farklı bir ağa açmak için `SUNUCU_ADRESI` değişkeni güncellenmeli ve güvenlik duvarı ayarları yapılmalıdır

---

**Geliştirici:** Cennet Cansu Değer — 23100011023
