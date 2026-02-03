# 🚀 th3ox web iptracker

Ziyaretçi IP adreslerini toplayan ve analiz eden gelişmiş web uygulaması.

## ⚡ Hızlı Başlangıç

### 1. Otomatik Kurulum (Tavsiye Edilen)
```cmd
setup.bat
```

Bu komut tüm gerekli paketleri yükler ve ngrok'u yapılandırır.

### 2. Programı Çalıştır
```bash
python ip_tracker.py
```

### 3. Herkes İçin URL Al
Program otomatik olarak internetten erişilebilir bir URL verecek:
```
✅ HERKES İÇİN İNTERNET URL'i:
   🌍 https://abc123.ngrok-free.app
```

Bu URL'i herkesle paylaşabilirsiniz!

## 📁 Proje Yapısı

```
ip-tracker-web/
├── ip_tracker.py         # Ana uygulama
├── requirements.txt      # Python bağımlılıkları
├── setup.bat            # Otomatik kurulum scripti
├── BAŞLANGIÇ.md         # Detaylı kurulum kılavuzu
└── README.md            # Bu dosya
```

## 🎯 Özellikler

- ✅ Otomatik internet URL'i (ngrok)
- ✅ Gerçek IP adresi tespiti
- ✅ Çoklu header desteği (X-Forwarded-For, CF-Connecting-IP)
- ✅ Production-ready WSGI server (waitress)
- ✅ Temiz ve kullanıcı dostu arayüz
- ✅ Otomatik sonuç kaydetme

## 📋 Gereksinimler

- Python 3.7+
- İnternet bağlantısı
- ngrok hesabı (ücretsiz)

## 🔧 Manuel Kurulum

```bash
cd src
pip install -r requirements.txt
```
pip install -r requirements.txt
```

ngrok token kurulumu:
```bash
# 1. https://dashboard.ngrok.com/signup - Üye ol
# 2. Token al ve kur:
ngrok config add-authtoken BURAYA_TOKEN_YAPIŞTIR
```

## 📊 Kullanım

```bash
Program size şunları soracak:
- Kaç saniye çalışsın? (varsayılan: 60)
- Hangi portta çalışsın? (varsayılan: 5000)

Sonuçlar otomatik olarak `ip_tracker_results.txt` dosyasına kaydedilir.

## 🌐 Erişim

Program çalıştığında size 3 yöntemle URL verir:

1. **ngrok** (öncelikli) - Herkes için internet URL'i
2. **localhost.run** (yedek) - SSH tunnel
3. **Yerel ağ** - Sadece aynı WiFi

## 🔒 Güvenlik

- Kişisel verileri koruyun (KVKK/GDPR)
- URL'i sadece güvendiğiniz kişilerle paylaşın
- Üretim ortamı için profesyonel hosting kullanın

## 📞 Destek

Detaylı kurulum için: [BAŞLANGIÇ.md](BAŞLANGIÇ.md)

---

**th3ox web iptracker v1.0**  
*2 dakikada kurulum, herkes için erişim* 🌍
