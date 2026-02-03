"""
th3ox web iptracker
Gelişmiş IP izleme ve analiz sistemi
Ziyaretçi IP adreslerini toplar ve analiz eder.
"""

from flask import Flask, request, render_template_string
from datetime import datetime, timedelta
import threading
import sys
import logging
import subprocess
import time
import re
import socket

try:
    from pyngrok import ngrok
    NGROK_AVAILABLE = True
except ImportError:
    NGROK_AVAILABLE = False

try:
    from waitress import serve
    WAITRESS_AVAILABLE = True
except ImportError:
    WAITRESS_AVAILABLE = False

# Flask ve Werkzeug loglarını sustur
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)
logging.getLogger('waitress').setLevel(logging.ERROR)

app = Flask(__name__)

# IP adreslerini ve zaman damgalarını saklamak için
visitor_ips = []
start_time = None
duration = 60  # saniye
localtunnel_process = None
localhost_run_process = None

def start_localhost_run(port):
    """localhost.run ile SSH tunnel oluştur (kurulum gerektirmez)"""
    try:
        # SSH'nin kurulu olup olmadığını kontrol et
        subprocess.run(['ssh', '-V'], capture_output=True, timeout=3)
        
        # localhost.run SSH tunnel başlat
        process = subprocess.Popen(
            ['ssh', '-o', 'StrictHostKeyChecking=no', '-o', 'ServerAliveInterval=60',
             '-R', f'80:localhost:{port}', 'nokey@localhost.run'],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            stdin=subprocess.PIPE,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        
        # URL'yi bekle
        for _ in range(15):
            line = process.stderr.readline()
            if not line:
                line = process.stdout.readline()
            
            # URL format: https://xxxx.lhr.life veya http://xxxx.localhost.run
            url_match = re.search(r'https?://[\w-]+\.(lhr\.life|localhost\.run)', line)
            if url_match:
                return process, url_match.group(0)
            
            time.sleep(0.5)
        
        process.terminate()
        return None, None
    except (FileNotFoundError, subprocess.TimeoutExpired, Exception):
        return None, None

def start_localtunnel(port):
    """localtunnel ile public URL oluştur"""
    try:
        # localtunnel'in kurulu olup olmadığını kontrol et
        subprocess.run(['lt', '--version'], capture_output=True, timeout=3)
        
        # localtunnel'i başlat
        process = subprocess.Popen(
            ['lt', '--port', str(port)],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
        )
        
        # URL'yi bekle
        for _ in range(10):
            line = process.stdout.readline()
            if 'your url is:' in line.lower():
                url_match = re.search(r'https://[\w-]+\.loca\.lt', line)
                if url_match:
                    return process, url_match.group(0)
            time.sleep(0.5)
        
        process.terminate()
        return None, None
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None, None
    except Exception:
        return None, None

# Ana sayfa HTML şablonu
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>th3ox web iptracker</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 800px;
            margin: 50px auto;
            padding: 20px;
            background-color: #f0f0f0;
        }
        .container {
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
        }
        .info {
            background-color: #e3f2fd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }
        .success {
            color: #4caf50;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🌐 th3ox web iptracker</h1>
        <div class="info">
            <p class="success">✓ IP adresiniz kaydedildi!</p>
            <p><strong>Zaman:</strong> {{ time }}</p>
            <p><strong>IP Adresiniz:</strong> {{ ip }}</p>
            <p>Bu sayfa {{ remaining }} saniye daha aktif olacak.</p>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def index():
    """Ana sayfa - ziyaretçi IP'sini kaydeder"""
    global visitor_ips, start_time
    
    # Gerçek IP adresini al (proxy/tunnel arkasında olsa bile)
    # Öncelik sırası: ngrok > cloudflare > X-Forwarded-For > remote_addr
    ip = None
    
    # 1. ngrok'un özel header'ı (en güvenilir)
    if request.headers.get("X-Forwarded-For"):
        # X-Forwarded-For: client, proxy1, proxy2 formatında olabilir
        # İlk IP gerçek client IP'sidir
        forwarded = request.headers.get("X-Forwarded-For")
        ip = forwarded.split(',')[0].strip()
    
    # 2. Cloudflare kullanılıyorsa
    elif request.headers.get("CF-Connecting-IP"):
        ip = request.headers.get("CF-Connecting-IP")
    
    # 3. Diğer proxy header'ları
    elif request.headers.get("X-Real-IP"):
        ip = request.headers.get("X-Real-IP")
    
    # 4. Son çare: remote_addr
    else:
        ip = request.remote_addr
    
    # Eğer hala 127.0.0.1 ise, tüm header'ları logla (debug için)
    if ip == "127.0.0.1" or ip.startswith("127.") or ip == "::1":
        print(f"\n⚠️  Yerel IP tespit edildi: {ip}")
        print("Debug - Tüm header'lar:")
        for header, value in request.headers:
            if 'ip' in header.lower() or 'forward' in header.lower() or 'real' in header.lower():
                print(f"  {header}: {value}")
    
    # IP ve zaman bilgisini kaydet
    visit_time = datetime.now()
    visitor_ips.append({
        'ip': ip,
        'time': visit_time.strftime('%Y-%m-%d %H:%M:%S'),
        'user_agent': request.headers.get('User-Agent', 'Unknown')
    })
    
    # Kalan süreyi hesapla
    elapsed = (datetime.now() - start_time).total_seconds()
    remaining = max(0, int(duration - elapsed))
    
    print(f"[{visit_time.strftime('%H:%M:%S')}] Yeni ziyaretçi: {ip}")
    
    return render_template_string(
        HTML_TEMPLATE,
        ip=ip,
        time=visit_time.strftime('%H:%M:%S'),
        remaining=remaining
    )

def stop_server():
    """Belirtilen süre sonunda sunucuyu durdur"""
    import time
    time.sleep(duration)
    print(f"\n{'='*60}")
    print("⏰ Süre doldu! Toplanan IP adresleri:")
    print(f"{'='*60}\n")
    
    if not visitor_ips:
        print("❌ Hiç ziyaretçi olmadı.\n")
    else:
        print(f"✓ Toplam {len(visitor_ips)} ziyaretçi kaydedildi:\n")
        
        # Benzersiz IP'leri bul
        unique_ips = {}
        for visitor in visitor_ips:
            ip = visitor['ip']
            if ip not in unique_ips:
                unique_ips[ip] = []
            unique_ips[ip].append(visitor['time'])
        
        # IP'leri göster
        for idx, (ip, times) in enumerate(unique_ips.items(), 1):
            print(f"{idx}. IP: {ip}")
            print(f"   Ziyaret sayısı: {len(times)}")
            print(f"   İlk ziyaret: {times[0]}")
            if len(times) > 1:
                print(f"   Son ziyaret: {times[-1]}")
            print()
    
    print(f"{'='*60}\n")
    
    # Sonuçları dosyaya kaydet
    with open('ip_tracker_results.txt', 'w', encoding='utf-8') as f:
        f.write(f"th3ox web iptracker - Sonuçlar\n")
        f.write(f"Tarih: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"{'='*60}\n\n")
        
        if visitor_ips:
            f.write(f"Toplam {len(visitor_ips)} ziyaret kaydedildi\n")
            f.write(f"Benzersiz IP sayısı: {len(unique_ips)}\n\n")
            
            for ip, times in unique_ips.items():
                f.write(f"IP: {ip}\n")
                f.write(f"Ziyaret sayısı: {len(times)}\n")
                f.write(f"Zaman damgaları: {', '.join(times)}\n\n")
    
    print("📁 Sonuçlar 'ip_tracker_results.txt' dosyasına kaydedildi.")
    print("\nProgramı kapatmak için Ctrl+C tuşlayın veya pencereyi kapatın.")
    
    # Tunnel'ları kapat
    if NGROK_AVAILABLE:
        try:
            ngrok.disconnect_all()
            ngrok.kill()
        except:
            pass
    
    global localtunnel_process, localhost_run_process
    
    if localtunnel_process:
        try:
            localtunnel_process.terminate()
            localtunnel_process.wait(timeout=3)
        except:
            pass
    
    if localhost_run_process:
        try:
            localhost_run_process.terminate()
            localhost_run_process.wait(timeout=3)
        except:
            pass
    
    # Sunucuyu durdur
    sys.exit(0)

def main():
    """Ana program"""
    global start_time
    
    print("""
╔════════════════════════════════════════════════════════════╗
║              th3ox web iptracker v1.0                      ║
║         Advanced IP Tracking & Analysis System             ║
╚════════════════════════════════════════════════════════════╝
    """)
    
    # Süreyi kullanıcıdan al (isteğe bağlı)
    global duration
    try:
        user_input = input("Kaç saniye çalışsın? (varsayılan 60 saniye): ").strip()
        if user_input:
            duration = int(user_input)
    except:
        duration = 60
    
    # Port seçimi
    port = 5000
    try:
        user_port = input("Hangi portta çalışsın? (varsayılan 5000): ").strip()
        if user_port:
            port = int(user_port)
    except:
        port = 5000
    
    start_time = datetime.now()
    end_time = start_time + timedelta(seconds=duration)
    
    print(f"\n✓ Sunucu başlatılıyor...")
    print(f"✓ Süre: {duration} saniye")
    print(f"✓ Başlangıç: {start_time.strftime('%H:%M:%S')}")
    print(f"✓ Bitiş: {end_time.strftime('%H:%M:%S')}")
    
    # Otomatik tunnel oluştur - ngrok öncelikli (en güvenilir)
    public_url = None
    tunnel = None
    global localtunnel_process, localhost_run_process
    
    # 1. ngrok dene (en güvenilir ve hızlı)
    if NGROK_AVAILABLE:
        try:
            print(f"\n🔗 Herkes için genel erişim URL'i oluşturuluyor (ngrok)...")
            tunnel = ngrok.connect(port, "http")
            public_url = tunnel.public_url
            print(f"\n{'='*60}")
            print(f"✅ HERKES İÇİN İNTERNET URL'i:")
            print(f"\n   🌍 {public_url}")
            print(f"\n{'='*60}")
            print(f"\n💡 Bu URL'i HERKESLE paylaşabilirsiniz - dünyanın her yerinden erişilebilir!")
            print(f"\n✓ ngrok kullanılıyor (en güvenilir)")
        except Exception as e:
            if 'authtoken' in str(e).lower():
                print(f"\n{'='*60}")
                print(f"⚠️  NGROK AUTHTOKEN KURULMAMIŞ!")
                print(f"\n🚀 HIZLI KURULUM (2 dakika):")
                print(f"\n   1. Komutu çalıştır: setup.bat")
                print(f"   2. Tarayıcı açılacak, Google ile giriş yap")
                print(f"   3. Token'i kopyala-yapıştır")
                print(f"   4. Programı tekrar çalıştır")
                print(f"\n   VEYA MANUEL:")
                print(f"   1. https://dashboard.ngrok.com/signup")
                print(f"   2. https://dashboard.ngrok.com/get-started/your-authtoken")
                print(f"   3. ngrok config add-authtoken TOKEN")
                print(f"\n{'='*60}")
                print(f"\nDiğer yöntemler deneniyor...\n")
            else:
                print(f"\n⚠️  ngrok bağlantısı kurulamadı: {e}")
    else:
        print(f"\n📁 pyngrok kurulu değil. Yüklemek için:")
        print(f"   pip install pyngrok")
        print(f"   veya: setup.bat çalıştır\n")
    
    # 2. localhost.run dene
    if not public_url:
        print(f"🔗 localhost.run deneniyor...")
        localhost_run_process, public_url = start_localhost_run(port)
        
        if public_url:
            print(f"\n{'='*60}")
            print(f"✅ HERKES İÇİN İNTERNET URL'i:")
            print(f"\n   🌍 {public_url}")
            print(f"\n{'='*60}")
            print(f"\n💡 Bu URL'i HERKESLE paylaşabilirsiniz!")
            print(f"\n✓ localhost.run kullanılıyor")
    
    # 3. localtunnel dene
    if not public_url:
        print(f"🔗 localtunnel deneniyor...")
        localtunnel_process, public_url = start_localtunnel(port)
        
        if public_url:
            print(f"\n{'='*60}")
            print(f"✅ HERKES İÇİN İNTERNET URL'i:")
            print(f"\n   🌍 {public_url}")
            print(f"\n{'='*60}")
            print(f"\n💡 Bu URL'i HERKESLE paylaşabilirsiniz!")
            print(f"\n✓ localtunnel kullanılıyor")
    
    if not public_url:
        print(f"\n{'='*60}")
        print(f"❌  HERKES İÇİN URL OLUŞTURULAMADI")
        print(f"\n⚠️  setup.bat dosyasını çalıştırarak ngrok kurun!")
        print(f"\n🌐 Şimdilik sadece yerel ağ adresleri:")
        print(f"   http://localhost:{port}")
        
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            print(f"   http://{local_ip}:{port}")
        except:
            pass
        print(f"\n⚠️  Sadece aynı WiFi'deki cihazlar erişebilir.")
        print(f"   Herkesin erişmesi için: setup.bat")
        print(f"{'='*60}")
    
    print(f"\n{'='*60}\n")
    
    # Zamanlayıcıyı başlat
    timer = threading.Thread(target=stop_server, daemon=True)
    timer.start()
    
    # WSGI sunucusunu başlat
    try:
        if WAITRESS_AVAILABLE:
            # Production-ready waitress server
            serve(app, host='0.0.0.0', port=port, threads=4, _quiet=True)
        else:
            # Flask development server (sessiz mod)
            import os
            os.environ['WERKZEUG_RUN_MAIN'] = 'true'
            app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n⏹️  Sunucu durduruldu.")
        stop_server()

if __name__ == '__main__':
    main()
