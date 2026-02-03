@echo off
echo ============================================================
echo     th3ox web iptracker - Otomatik Kurulum
echo ============================================================
echo.

echo [1/3] Python paketleri yukleniyor...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo HATA: Paketler yuklenemedi!
    pause
    exit /b 1
)
echo      Paketler yuklendi!
echo.

echo [2/3] ngrok authtoken kurulumu...
echo.
echo ngrok herkesin erisebilmesi icin gerekli.
echo Simdi otomatik olarak ngrok web sayfasi acilacak.
echo.
echo YAPMANIZ GEREKENLER:
echo   1. Uye olun (Google ile 10 saniye)
echo   2. "Your Authtoken" sayfasinda token'i kopyalayin
echo   3. Buraya yapisirin
echo.
pause

echo Tarayici aciliyor...
start https://dashboard.ngrok.com/get-started/your-authtoken
echo.
echo.

set /p token="ngrok authtoken'inizi yapisirin: "

if "%token%"=="" (
    echo HATA: Token bos olamaz!
    pause
    exit /b 1
)

echo.
echo Token kuruluyor...
ngrok config add-authtoken %token%
if %errorlevel% neq 0 (
    echo HATA: Token kurulamadi!
    pause
    exit /b 1
)

echo      Token basariyla kuruldu!
echo.

echo [3/3] Test ediliyor...
python -c "from pyngrok import ngrok; print('ngrok hazir!')"
if %errorlevel% neq 0 (
    echo HATA: ngrok test basarisiz!
    pause
    exit /b 1
)

echo.
echo ============================================================
echo     KURULUM TAMAMLANDI!
echo ============================================================
echo.
echo Artik programi calistirabiliriniz:
echo     python ip_tracker.py
echo.
echo Herkese acik bir URL alacaksiniz!
echo.
pause
