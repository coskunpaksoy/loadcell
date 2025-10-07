# 🎯 Load Cell Monitor Pro - Windows Kurulum Rehberi

## 📦 İndirme ve Kurulum

### Seçenek 1: EXE-Style Bundle (Önerilen) ⭐
**Dosya:** `LoadCellMonitor-EXE-Bundle-v1.0.zip` (372KB)

1. **İndir ve Çıkar:**
   - ZIP dosyasını Windows PC'ye indir
   - Sağ tık → "Extract All" → Klasör seç

2. **Kurulum (Otomatik):**
   - `LoadCellMonitor-Setup.exe.bat` dosyasına **sağ tık**
   - **"Run as Administrator"** seç
   - Kurulum türünü seç:
     - `1` = Program Files (Sistem geneli)
     - `2` = Kullanıcı klasörü  
     - `3` = Portable (mevcut klasör)

3. **Çalıştırma:**
   - Desktop kısayoluna tıkla: **"Load Cell Monitor Pro"**
   - VEYA Start Menu → Load Cell Systems → Load Cell Monitor Pro
   - VEYA `LoadCellMonitor.exe.bat` dosyasına çift tıkla

### Seçenek 2: Standard Package
**Dosya:** `LoadCellMonitorPro-Windows-v1.0.zip` (368KB)

1. ZIP'i çıkar
2. `scripts/install.bat` dosyasını yönetici olarak çalıştır
3. `LoadCellMonitor.bat` ile başlat

## 🔧 Sistem Gereksinimleri

### Zorunlu:
- ✅ **Windows 10/11** (64-bit)
- ✅ **Python 3.8+** (otomatik kontrol edilir)
- ✅ **2GB RAM** 
- ✅ **500MB disk alanı**

### Opsiyonel:
- 🔌 **RS232 Serial Port** (donanım bağlantısı için)
- 🔗 **USB-to-RS232 Converter** (modern PC'lerde)

## 🚀 İlk Başlatma

### 1. Otomatik Başlatma
Program açıldığında otomatik olarak:
- ✅ Python bağımlılıkları yüklenir
- ✅ Backend server başlar (Port 8001)  
- ✅ Frontend server başlar (Port 3000)
- ✅ Tarayıcı açılır → http://localhost:3000

### 2. Manuel Başlatma (Sorun durumunda)
```cmd
cd LoadCellMonitorPro-Windows
LoadCellMonitor.bat
```

## ⚙️ Load Cell Bağlantısı

### Donanım Bağlantısı:
1. **RS232 Kablosu** ile load cell'i PC'ye bağla
2. **Device Manager** → Ports → COM port numarasını not et
3. Load cell'in **güç kaynağını** bağla

### Yazılım Konfigürasyonu:
1. **Ayarlar** sekmesine git
2. **"RS232 Seri Port Bağlantısı"** bölümünde:
   - 🔄 **Yenile** butonuna bas (COM portları tarar)
   - 📡 **COM Port** seç (örn: COM1, COM3)  
   - ⚡ **Baud Rate** seç (genelde 9600)
   - 🔌 **"Bağlan"** butonuna tıkla

### Desteklenen Load Cell Protokolleri:
- **Standard**: `42.5 kg`
- **Mettler Toledo**: `S 42.5 kg`  
- **Sartorius**: `42.5 kg ST`
- **Ohaus**: `42.5 kg OK`
- **Custom**: `WEIGHT:42.5,UNIT:kg`

## 📊 Kullanım

### İzleme Sekmesi:
- 🎯 **Gerçek Zamanlı Ağırlık**: Büyük sayısal gösterge
- 📈 **Min/Max Değerler**: Otomatik takip
- 🔄 **Tare (Sıfırla)**: Mevcut ağırlığı sıfır yap
- ⚖️ **Kalibre Et**: Bilinen ağırlık ile hassas ayar
- 📊 **Canlı Grafik**: Trend analizi

### Ayarlar Sekmesi:
- 📋 **Sistem Bilgileri**: Part no, seri no, operatör
- 🔌 **RS232 Bağlantısı**: Port ve protokol ayarları  
- 🚨 **Alarm Limitleri**: Min/max ağırlık uyarıları

### Geçmiş Sekmesi:
- 📈 **İstatistikler**: 24 saatlik analiz
- 💾 **CSV Export**: Excel'de açılabilir veri
- 🔄 **Veri Yenileme**: Güncel istatistikler

## 🛠️ Sorun Giderme

### COM Port Algılanmıyor:
1. **Device Manager** → Ports kontrol et
2. **USB-to-RS232 driver** yükle
3. Kabloyu yeniden tak
4. **Yenile** butonuna bas

### Bağlantı Kurulamıyor:
1. Farklı **baud rate** dene (1200, 2400, 4800, 9600, 19200)
2. Load cell **güç kaynağını** kontrol et  
3. **Kablo bağlantılarını** kontrol et
4. Başka program COM portunu kullanıyor olabilir

### Veri Gelmiyor:
1. Load cell **protokolünü** değiştir
2. **Manuel komut** gönder (Settings → Serial)
3. Kablo **pin konfigürasyonunu** kontrol et
4. Load cell **datasheet**'ini kontrol et

### Program Açılmıyor:
1. **Python yüklü mü?** → python.org'dan indir
2. **Yönetici olarak çalıştır**
3. **Antivirus** geçici kapat
4. **Windows Defender** exception ekle

### Port 8001/3000 Kullanımda:
1. Diğer programları kapat
2. Windows'u yeniden başlat  
3. **Netstat -an** ile port kontrolü
4. **Task Manager** → Python process'lerini sonlandır

## 🔐 Güvenlik

### Windows Defender:
- İlk çalıştırmada **"More info"** → **"Run anyway"**
- Kalıcı çözüm: **Exclusion** ekle

### Antivirus:
- `.bat` dosyalarını **whitelist**'e ekle
- Kurulum klasörünü **exception** yap

## 📞 Destek

### Teknik Destek:
- 📧 **Email**: support@loadcellsystems.com
- 📱 **Telefon**: +90 xxx xxx xx xx
- 🌐 **Website**: www.loadcellsystems.com

### Self-Help:
- 📖 **Dokümantasyon**: `docs/README.txt`
- 🔧 **Teknik Detaylar**: `docs/TECHNICAL.txt`  
- 🎥 **Video Rehberler**: YouTube kanalımız

## 🔄 Güncelleme

### Otomatik Güncelleme:
- Program başlangıcında yeni versiyon kontrolü
- Notification ile bildirim

### Manuel Güncelleme:
1. Yeni ZIP dosyasını indir
2. Eski kurulumu **Uninstall.exe.bat** ile kaldır
3. Yeni versiyonu kur
4. Ayarlar otomatik korunur

## 📝 Lisans

**Load Cell Monitor Pro v1.0.0**
Copyright © 2025 Load Cell Systems

Bu yazılım profesyonel kullanım içindir. İzinsiz kopyalama, dağıtım veya değiştirme yasaktır.

---

**🎯 Başarılı kurulum için bu rehberi adım adım takip edin!**
