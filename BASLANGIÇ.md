# 🚀 HIZLI BAŞLANGIÇ - th3ox web iptracker

## ⚡ 2 Dakikada Kurulum

### Windows Kullanıcıları (EN KOLAY):

```cmd
setup.bat
```

Bu komut:
- ✅ Tüm paketleri yükler
- ✅ Tarayıcıda ngrok sayfasını açar  
- ✅ Token'i otomatik kurar
- ✅ Test eder

**İşlem:**
1. `setup.bat` çalıştır
2. Tarayıcıda Google ile giriş yap (10 saniye)
3. Token'i kopyala-yapıştır
4. `python ip_tracker.py` çalıştır
5. HERKES için URL al! 🌍

---

### Manuel Kurulum:

```bash
# 1. Paketleri yükle
pip install -r requirements.txt

# 2. ngrok token kur (gerekli!)
# https://dashboard.ngrok.com/signup adresinden üye ol
# https://dashboard.ngrok.com/get-started/your-authtoken adresinden token al
ngrok config add-authtoken BURAYA_TOKEN_YAPIŞTIR

# 3. Çalıştır
python ip_tracker.py
```

---

## 🎯 Kullanım

```bash
python ip_tracker.py
```

Program size **herkesin erişebileceği** bir URL verecek:
```
✅ HERKES İÇİN İNTERNET URL'i:

   🌍 https://abc123.ngrok-free.app

💡 Bu URL'i HERKESLE paylaşabilirsiniz!
```

Bu URL'i:
- WhatsApp'ta paylaş
- Instagram'da paylaş  
- E-posta ile gönder
- SMS'le yolla

**Dünya çapında HERKES** bu URL'e tıklayıp girebilir!

---

## 📋 Gereksinimler

- Python 3.7+
- İnternet bağlantısı
- ngrok hesabı (ücretsiz)

---

## ❓ Sık Sorulan Sorular

**S: Neden ngrok?**  
C: ngrok en güvenilir ve hızlı tunnel servisi. Herkesin erişebilmesi için gerekli.

**S: ngrok ücretli mi?**  
C: Hayır! Ücretsiz hesap yeterli. Sınırsız kullanım.

**S: Token nedir?**  
C: ngrok'un sizi tanıması için gerekli şifre. 1 kez kurulur, sonra hep çalışır.

**S: localhost.run neden kullanmıyoruz?**  
C: ngrok daha güvenilir ve hızlı. localhost.run bazen yavaş olabiliyor.

**S: Sadece ben mi görebilirim?**  
C: Hayır! ngrok URL'i alan HERKES görebilir. İstanbul'dan, New York'tan, Tokyo'dan - fark etmez!

---

## 🛠️ Sorun Giderme

### "pyngrok bulunamadı"
```bash
pip install pyngrok
```

### "authtoken hatası"
```bash
setup.bat
# veya manuel:
ngrok config add-authtoken YOUR_TOKEN
```

### "Port kullanımda"
Programı başka bir port ile çalıştırın (5001, 8000, 3000)

---

## 📞 Destek

Kurulumda sorun mu yaşıyorsunuz?

1. `setup.bat` dosyasını çalıştırın (otomatik kurulum)
2. [NGROK_SETUP.md](NGROK_SETUP.md) dosyasına bakın
3. [SETUP.md](SETUP.md) dosyasını okuyun

---

**th3ox web iptracker v1.0**  
*setup.bat ile 2 dakikada herkes için URL!* 🌍
