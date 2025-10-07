Load Cell Monitor Pro v1.0 - Native Windows Desktop Application
=================================================================

GERÇEK NATIVE WINDOWS GUI UYGULAMASI
====================================

Bu, HTML/browser tabanlı değil, tamamen bağımsız Windows GUI uygulamasıdır.
Python Tkinter ile oluşturulmuş native desktop arayüzü kullanır.

ÖZELLİKLER:
===========
✅ Native Windows GUI (Tkinter-based)
✅ Doğrudan RS232 serial port bağlantısı  
✅ Gerçek load cell protokol desteği
✅ Çoklu protokol parsing (Mettler, Sartorius, Ohaus, etc.)
✅ Gerçek zamanlı grafik (matplotlib)
✅ Alarm sistemi ve uyarılar
✅ CSV veri dışa aktarımı
✅ Sistem bilgileri yönetimi
✅ Kalibrasyon ve tare işlemleri
✅ Tamamen offline çalışma
✅ Professional Windows arayüzü

SİSTEM GEREKSİNİMLERİ:
======================
- Windows 10/11 (64-bit)
- Python 3.8+ (python.org'dan indirilebilir)
- RS232 Serial Port veya USB-to-RS232 dönüştürücü
- 2GB RAM
- 500MB disk alanı

KURULUM:
========
1. Python'u https://python.org/downloads adresinden indirin ve kurun
   (Kurulum sırasında "Add Python to PATH" seçeneğini işaretleyin)
2. scripts/Install-Native-Desktop.bat dosyasını Yönetici olarak çalıştırın
3. Kurulum seçeneklerinden birini seçin
4. Masaüstü kısayolundan başlatın

HIZLI BAŞLATMA:
===============
1. LoadCellMonitor-Native.bat dosyasına çift tıklayın
2. Python bağımlılıkları otomatik yüklenecek
3. Native Windows GUI açılacak
4. Browser gerekmez - doğrudan Windows arayüzü

KULLANIM:
=========
1. Uygulamayı başlatın (Native GUI penceresi açılır)
2. Load cell'inizi RS232 kablosu ile bilgisayara bağlayın
3. "AYARLAR" sekmesine gidin
4. "RS232 SERİ PORT BAĞLANTISI" bölümünde:
   - 🔄 Yenile butonuna basın (COM portları taranır)
   - COM Port seçin (örn: COM3)
   - Baud Rate seçin (genellikle 9600)
   - 🔌 BAĞLAN butonuna tıklayın
5. "İZLEME" sekmesine geçin
6. Gerçek zamanlı ağırlık verilerini görün

DESTEKLENEN LOAD CELL PROTOKOLLERİ:
===================================
✓ Standard Format: "12.345 kg"
✓ Mettler Toledo: "S 12.345 kg" 
✓ Sartorius: "12.345 kg ST"
✓ Ohaus: "12.345 kg OK"
✓ AND Weighing: "12.345,kg"
✓ A&D: "+12.345kg"
✓ Scientific Notation: "1.2345E+02"
✓ HBM Force: "123.45 N" (converts to mass)
✓ European Decimal: "12,345.67 kg"
✓ Custom Protocol: "WEIGHT:12.345,UNIT:kg"

BAUD RATE DESTEĞİ:
==================
1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200

NATIVE GUI ÖZELLİKLERİ:
========================
- Windows Vista/10/11 native görünüm
- Tkinter widgets (native Windows controls)
- Matplotlib gerçek zamanlı grafikler
- Native file dialogs (CSV export için)
- Windows messagebox uyarıları
- Professional color scheme
- Responsive layout
- Multi-tab navigation

SORUN GİDERME:
==============
PROBLEM: "Python bulunamadı" hatası
ÇÖZÜM: Python'u python.org'dan indirin ve PATH'e ekleyin

PROBLEM: COM port görünmüyor  
ÇÖZÜM: Device Manager → Ports kontrol edin, driver kurun

PROBLEM: Bağlantı kurulamıyor
ÇÖZÜM: Farklı baud rate deneyin, kablo kontrolü yapın

PROBLEM: Veri gelmiyor
ÇÖZÜM: Load cell protokolü doğru mu kontrol edin

PROBLEM: GUI açılmıyor
ÇÖZÜM: Python matplotlib ve tkinter yüklenmiş mi kontrol edin

TEKNİK DETAYLAR:
================
- GUI Framework: Python Tkinter (native Windows)
- Grafik: Matplotlib with TkAgg backend  
- Serial: PySerial library
- Data Format: Real-time weight parsing
- File I/O: Native Windows dialogs
- Threading: Background serial reading
- Error Handling: Comprehensive exception management

PERFORMANS:
===========
- Startup Time: 2-3 saniye
- Memory Usage: ~50-80MB
- CPU Usage: <5% normal operation
- Real-time Rate: Configurable (default 10Hz)
- Supported Weight Range: -10,000 to +10,000 units

GÜVENLİK:
=========
- Local application (no network access)
- No data transmission
- Local file storage only
- Serial port exclusive access

DESTEK:
=======
Email: support@loadcellsystems.com
Dokümantasyon: docs/ klasörü
Technical: TECHNICAL.txt
