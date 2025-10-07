import React, { useState, useEffect, useCallback } from 'react';
import './App.css';

// Native Desktop Load Cell Monitor Pro
const DesktopLoadCellApp = () => {
  const [currentWeight, setCurrentWeight] = useState(0);
  const [minWeight, setMinWeight] = useState(0);
  const [maxWeight, setMaxWeight] = useState(0);
  const [unit, setUnit] = useState('kg');
  const [isConnected, setIsConnected] = useState(false);
  const [alarmStatus, setAlarmStatus] = useState(null);
  const [chartData, setChartData] = useState([]);
  const [settings, setSettings] = useState({
    alarmMin: 0,
    alarmMax: 100,
    alarmEnabled: false
  });
  const [systemInfo, setSystemInfo] = useState({
    part_number: '',
    serial_number: '',
    date_time: '',
    operator: ''
  });
  const [serialPorts, setSerialPorts] = useState([]);
  const [selectedPort, setSelectedPort] = useState('');
  const [baudRate, setBaudRate] = useState(9600);
  const [serialConnected, setSerialConnected] = useState(false);
  const [statistics, setStatistics] = useState(null);
  const [activeTab, setActiveTab] = useState('monitor');
  const [isElectron, setIsElectron] = useState(false);

  // Check if running in Electron
  useEffect(() => {
    setIsElectron(window.electronAPI !== undefined);
  }, []);

  // Navigation handler
  const handleTabChange = useCallback((tabName) => {
    console.log(`Switching to tab: ${tabName}`);
    setActiveTab(tabName);
  }, []);

  // Real-time weight data from Electron IPC
  useEffect(() => {
    if (!isElectron) return;

    const unsubscribe = window.electronAPI.onWeightData((event, data) => {
      setCurrentWeight(data.weight);
      setMinWeight(data.min_weight);
      setMaxWeight(data.max_weight);
      setUnit(data.unit);
      setAlarmStatus(data.alarm_status);

      // Add to chart data (keep last 50 points)
      setChartData(prev => {
        const newData = [...prev, {
          timestamp: new Date(data.timestamp),
          weight: data.weight
        }];
        return newData.slice(-50);
      });
    });

    return unsubscribe;
  }, [isElectron]);

  // Load initial data
  useEffect(() => {
    if (!isElectron) return;
    
    loadAlarmSettings();
    loadSystemInfo();
    loadStatistics();
    loadSerialPorts();
    checkSerialStatus();
  }, [isElectron]);

  const loadSystemInfo = async () => {
    if (!isElectron) return;
    try {
      const response = await window.electronAPI.apiCall('/api/settings/system');
      setSystemInfo(response);
    } catch (error) {
      console.error('Error loading system info:', error);
    }
  };

  const loadAlarmSettings = async () => {
    if (!isElectron) return;
    try {
      const response = await window.electronAPI.apiCall('/api/settings/alarm');
      setSettings({
        alarmMin: response.min_weight,
        alarmMax: response.max_weight,
        alarmEnabled: response.enabled
      });
    } catch (error) {
      console.error('Error loading alarm settings:', error);
    }
  };

  const loadStatistics = async () => {
    if (!isElectron) return;
    try {
      const response = await window.electronAPI.apiCall('/api/statistics?hours=24');
      setStatistics(response);
    } catch (error) {
      console.error('Error loading statistics:', error);
    }
  };

  const loadSerialPorts = async () => {
    if (!isElectron) return;
    try {
      const response = await window.electronAPI.getSerialPorts();
      setSerialPorts(response.ports || []);
    } catch (error) {
      console.error('Error loading serial ports:', error);
    }
  };

  const checkSerialStatus = async () => {
    if (!isElectron) return;
    try {
      const response = await window.electronAPI.getSerialStatus();
      setSerialConnected(response.connected || false);
      setIsConnected(response.connected || false);
      if (response.port) {
        setSelectedPort(response.port);
      }
      if (response.baudrate) {
        setBaudRate(response.baudrate);
      }
    } catch (error) {
      console.error('Error checking serial status:', error);
    }
  };

  const handleTare = async () => {
    if (!isElectron) return;
    try {
      await window.electronAPI.apiCall('/api/tare', 'POST');
      setMinWeight(0);
      setMaxWeight(0);
      window.electronAPI.showNotification('Load Cell Monitor', 'Tare işlemi tamamlandı');
    } catch (error) {
      console.error('Error setting tare:', error);
    }
  };

  const handleCalibrate = async () => {
    if (!isElectron) return;
    const knownWeight = prompt('Kalibrasyon için bilinen ağırlığı girin (kg):');
    if (knownWeight && !isNaN(knownWeight)) {
      try {
        await window.electronAPI.apiCall(`/api/calibrate?known_weight=${parseFloat(knownWeight)}`, 'POST');
        window.electronAPI.showNotification('Load Cell Monitor', 'Kalibrasyon başarılı!');
      } catch (error) {
        console.error('Error calibrating:', error);
        alert('Kalibrasyon hatası!');
      }
    }
  };

  const handleSystemInfoUpdate = async () => {
    if (!isElectron) return;
    try {
      await window.electronAPI.apiCall('/api/settings/system', 'POST', systemInfo);
      window.electronAPI.showNotification('Load Cell Monitor', 'Sistem bilgileri güncellendi!');
    } catch (error) {
      console.error('Error updating system info:', error);
      alert('Sistem bilgileri güncellenirken hata oluştu!');
    }
  };

  const handleAlarmSettingsUpdate = async () => {
    if (!isElectron) return;
    try {
      await window.electronAPI.apiCall('/api/settings/alarm', 'POST', null, {
        min_weight: settings.alarmMin,
        max_weight: settings.alarmMax,
        enabled: settings.alarmEnabled
      });
      window.electronAPI.showNotification('Load Cell Monitor', 'Alarm ayarları güncellendi!');
    } catch (error) {
      console.error('Error updating alarm settings:', error);
      alert('Alarm ayarları güncellenirken hata oluştu!');
    }
  };

  const handleSerialConnect = async () => {
    if (!isElectron) return;
    try {
      const response = await window.electronAPI.connectSerial(selectedPort, baudRate);
      
      if (response.connected) {
        setSerialConnected(true);
        setIsConnected(true);
        window.electronAPI.showNotification('Load Cell Monitor', 'Serial bağlantısı başarılı!');
      } else {
        alert('Serial bağlantısı başarısız: ' + (response.error || 'Bilinmeyen hata'));
      }
    } catch (error) {
      console.error('Error connecting serial:', error);
      alert('Serial bağlantı hatası!');
    }
  };

  const handleSerialDisconnect = async () => {
    if (!isElectron) return;
    try {
      await window.electronAPI.disconnectSerial();
      setSerialConnected(false);
      setIsConnected(false);
      window.electronAPI.showNotification('Load Cell Monitor', 'Serial bağlantısı kesildi!');
    } catch (error) {
      console.error('Error disconnecting serial:', error);
      alert('Serial bağlantı kesme hatası!');
    }
  };

  const handleExportCSV = async () => {
    if (!isElectron) return;
    try {
      const result = await window.electronAPI.showSaveDialog({
        title: 'CSV Dosyası Kaydet',
        defaultPath: 'loadcell_readings.csv',
        filters: [
          { name: 'CSV Files', extensions: ['csv'] },
          { name: 'All Files', extensions: ['*'] }
        ]
      });
      
      if (!result.canceled && result.filePath) {
        const response = await window.electronAPI.apiCall('/api/export/csv?hours=24');
        await window.electronAPI.saveFile(result.filePath, response);
        window.electronAPI.showNotification('Load Cell Monitor', 'CSV dosyası başarıyla kaydedildi!');
      }
    } catch (error) {
      console.error('Error exporting CSV:', error);
      alert('CSV export hatası!');
    }
  };

  // Window controls
  const handleMinimize = () => {
    if (isElectron) window.electronAPI.minimizeWindow();
  };

  const handleMaximize = () => {
    if (isElectron) window.electronAPI.maximizeWindow();
  };

  const handleClose = () => {
    if (isElectron) window.electronAPI.closeWindow();
  };

  // Simple Chart Component
  const SimpleChart = ({ data }) => {
    if (!data || data.length === 0) return <div>Veri yükleniyor...</div>;

    const maxWeight = Math.max(...data.map(d => d.weight));
    const minWeight = Math.min(...data.map(d => d.weight));
    const range = maxWeight - minWeight || 1;

    return (
      <div className="chart-container">
        <svg width="100%" height="200" className="weight-chart">
          {data.map((point, index) => {
            if (index === 0) return null;
            const prevPoint = data[index - 1];
            
            const x1 = ((index - 1) / (data.length - 1)) * 100;
            const x2 = (index / (data.length - 1)) * 100;
            const y1 = ((maxWeight - prevPoint.weight) / range) * 80 + 10;
            const y2 = ((maxWeight - point.weight) / range) * 80 + 10;

            return (
              <line
                key={index}
                x1={`${x1}%`}
                y1={`${y1}%`}
                x2={`${x2}%`}
                y2={`${y2}%`}
                stroke="#3B82F6"
                strokeWidth="2"
              />
            );
          })}
        </svg>
      </div>
    );
  };

  if (!isElectron) {
    return (
      <div className="loading-screen">
        <h2>Load Cell Monitor Pro</h2>
        <p>Bu uygulama sadece native desktop modunda çalışır.</p>
        <p>Lütfen Electron uygulamasını başlatın.</p>
      </div>
    );
  }

  return (
    <div className="desktop-dashboard">
      {/* Native Window Controls */}
      <div className="window-controls">
        <button className="control-btn minimize" onClick={handleMinimize}>−</button>
        <button className="control-btn maximize" onClick={handleMaximize}>□</button>
        <button className="control-btn close" onClick={handleClose}>×</button>
      </div>

      {/* Header */}
      <div className="header">
        <h1>Load Cell Monitor Pro</h1>
        <div className="connection-status">
          <span className={`status-indicator ${isConnected ? 'connected' : 'disconnected'}`}>
            {isConnected ? '● BAĞLI' : '● BAĞLANTISIZ'}
          </span>
        </div>
      </div>

      {/* Navigation */}
      <div className="navigation">
        <button 
          className={activeTab === 'monitor' ? 'active' : ''}
          onClick={() => handleTabChange('monitor')}
        >
          İZLEME
        </button>
        <button 
          className={activeTab === 'settings' ? 'active' : ''}
          onClick={() => handleTabChange('settings')}
        >
          AYARLAR
        </button>
        <button 
          className={activeTab === 'history' ? 'active' : ''}
          onClick={() => handleTabChange('history')}
        >
          GEÇMİŞ
        </button>
      </div>

      {/* Main Content */}
      {activeTab === 'monitor' && (
        <div className="monitor-tab">
          {/* System Info Display */}
          <div className="system-info-display">
            <div className="info-grid">
              <div className="info-item">
                <span className="info-label">PART Number:</span>
                <span className="info-value">{systemInfo.part_number || 'Belirtilmedi'}</span>
              </div>
              <div className="info-item">
                <span className="info-label">Seri NO:</span>
                <span className="info-value">{systemInfo.serial_number || 'Belirtilmedi'}</span>
              </div>
              <div className="info-item">
                <span className="info-label">Tarih/Saat:</span>
                <span className="info-value">{systemInfo.date_time || 'Belirtilmedi'}</span>
              </div>
              <div className="info-item">
                <span className="info-label">Operator:</span>
                <span className="info-value">{systemInfo.operator || 'Belirtilmedi'}</span>
              </div>
            </div>
          </div>

          {/* Alarm Status */}
          {alarmStatus && (
            <div className="alarm-alert">
              ⚠️ {alarmStatus}
            </div>
          )}

          {/* Main Weight Display */}
          <div className="weight-display">
            <div className="current-weight">
              <span className="weight-value">{currentWeight.toFixed(2)}</span>
              <span className="weight-unit">{unit}</span>
            </div>
          </div>

          {/* Min/Max Display */}
          <div className="stats-row">
            <div className="stat-box">
              <span className="stat-label">Min</span>
              <span className="stat-value">{minWeight.toFixed(2)} {unit}</span>
            </div>
            <div className="stat-box">
              <span className="stat-label">Max</span>
              <span className="stat-value">{maxWeight.toFixed(2)} {unit}</span>
            </div>
          </div>

          {/* Control Buttons */}
          <div className="control-buttons">
            <button className="tare-btn" onClick={handleTare}>
              🔄 SIFIRLA (TARE)
            </button>
            <button className="calibrate-btn" onClick={handleCalibrate}>
              ⚖️ KALİBRE ET
            </button>
          </div>

          {/* Real-time Chart */}
          <div className="chart-section">
            <h3>GERÇEK ZAMANLI GRAFİK</h3>
            <SimpleChart data={chartData} />
          </div>
        </div>
      )}

      {activeTab === 'settings' && (
        <div className="settings-tab">
          <div className="settings-sections">
            {/* System Information Section */}
            <div className="settings-section">
              <h3>SİSTEM BİLGİLERİ</h3>
              <div className="settings-form">
                <div className="form-row">
                  <div className="form-group">
                    <label>PART Number:</label>
                    <input
                      type="text"
                      value={systemInfo.part_number}
                      onChange={(e) => setSystemInfo({...systemInfo, part_number: e.target.value})}
                      placeholder="Part numarasını girin"
                    />
                  </div>
                  <div className="form-group">
                    <label>Seri NO:</label>
                    <input
                      type="text"
                      value={systemInfo.serial_number}
                      onChange={(e) => setSystemInfo({...systemInfo, serial_number: e.target.value})}
                      placeholder="Seri numarasını girin"
                    />
                  </div>
                </div>
                
                <div className="form-row">
                  <div className="form-group">
                    <label>Tarih ve SAAT:</label>
                    <input
                      type="datetime-local"
                      value={systemInfo.date_time}
                      onChange={(e) => setSystemInfo({...systemInfo, date_time: e.target.value})}
                    />
                  </div>
                  <div className="form-group">
                    <label>OPERATOR:</label>
                    <input
                      type="text"
                      value={systemInfo.operator}
                      onChange={(e) => setSystemInfo({...systemInfo, operator: e.target.value})}
                      placeholder="Operator adını girin"
                    />
                  </div>
                </div>
                
                <button className="update-btn" onClick={handleSystemInfoUpdate}>
                  Sistem Bilgilerini Güncelle
                </button>
              </div>
            </div>

            {/* Serial Connection Section */}
            <div className="settings-section">
              <h3>RS232 SERİ PORT BAĞLANTISI</h3>
              <div className="settings-form">
                <div className="connection-status-bar">
                  <span className={`connection-indicator ${serialConnected ? 'connected' : 'disconnected'}`}>
                    {serialConnected ? '● BAĞLI' : '● BAĞLANTISIZ'}
                  </span>
                  <button 
                    className="refresh-btn" 
                    onClick={loadSerialPorts}
                    title="Portları Yenile"
                  >
                    🔄
                  </button>
                </div>
                
                <div className="form-row">
                  <div className="form-group">
                    <label>COM PORT:</label>
                    <select
                      value={selectedPort}
                      onChange={(e) => setSelectedPort(e.target.value)}
                      disabled={serialConnected}
                    >
                      <option value="">PORT SEÇİN</option>
                      {serialPorts.map((port) => (
                        <option key={port.port} value={port.port}>
                          {port.port} - {port.description}
                        </option>
                      ))}
                    </select>
                  </div>
                  
                  <div className="form-group">
                    <label>BAUD RATE:</label>
                    <select
                      value={baudRate}
                      onChange={(e) => setBaudRate(parseInt(e.target.value))}
                      disabled={serialConnected}
                    >
                      <option value={1200}>1200</option>
                      <option value={2400}>2400</option>
                      <option value={4800}>4800</option>
                      <option value={9600}>9600</option>
                      <option value={19200}>19200</option>
                      <option value={38400}>38400</option>
                      <option value={57600}>57600</option>
                      <option value={115200}>115200</option>
                    </select>
                  </div>
                </div>
                
                <div className="serial-buttons">
                  {!serialConnected ? (
                    <button 
                      className="connect-btn"
                      onClick={handleSerialConnect}
                      disabled={!selectedPort}
                    >
                      🔌 BAĞLAN
                    </button>
                  ) : (
                    <button 
                      className="disconnect-btn"
                      onClick={handleSerialDisconnect}
                    >
                      ❌ BAĞLANTIYI KES
                    </button>
                  )}
                </div>
                
                <div className="serial-info">
                  <small>
                    Load cell cihazınızı RS232 kablosu ile bilgisayarınıza bağlayın.
                    Cihazınızın protokolü otomatik olarak algılanacaktır.
                  </small>
                </div>
              </div>
            </div>

            {/* Alarm Settings Section */}
            <div className="settings-section">
              <h3>ALARM AYARLARI</h3>
              <div className="settings-form">
                <div className="form-group">
                  <label>
                    <input
                      type="checkbox"
                      checked={settings.alarmEnabled}
                      onChange={(e) => setSettings({...settings, alarmEnabled: e.target.checked})}
                    />
                    Alarm Sistemi Aktif
                  </label>
                </div>
                
                <div className="form-row">
                  <div className="form-group">
                    <label>Minimum Ağırlık Alarmı (kg):</label>
                    <input
                      type="number"
                      value={settings.alarmMin}
                      onChange={(e) => setSettings({...settings, alarmMin: parseFloat(e.target.value) || 0})}
                      step="0.1"
                    />
                  </div>
                  
                  <div className="form-group">
                    <label>Maksimum Ağırlık Alarmı (kg):</label>
                    <input
                      type="number"
                      value={settings.alarmMax}
                      onChange={(e) => setSettings({...settings, alarmMax: parseFloat(e.target.value) || 100})}
                      step="0.1"
                    />
                  </div>
                </div>
                
                <button className="update-btn" onClick={handleAlarmSettingsUpdate}>
                  Alarm Ayarlarını Güncelle
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {activeTab === 'history' && (
        <div className="history-tab">
          <h3>Geçmiş Veriler ve İstatistikler</h3>
          
          {statistics && (
            <div className="statistics-grid">
              <div className="stat-card">
                <h4>Toplam Ölçüm</h4>
                <p>{statistics.total_readings}</p>
              </div>
              <div className="stat-card">
                <h4>Ortalama Ağırlık</h4>
                <p>{statistics.average_weight?.toFixed(2)} kg</p>
              </div>
              <div className="stat-card">
                <h4>Minimum</h4>
                <p>{statistics.min_weight?.toFixed(2)} kg</p>
              </div>
              <div className="stat-card">
                <h4>Maksimum</h4>
                <p>{statistics.max_weight?.toFixed(2)} kg</p>
              </div>
            </div>
          )}
          
          <div className="export-section">
            <button className="export-btn" onClick={handleExportCSV}>
              📊 CSV Olarak Dışa Aktar
            </button>
            <button className="export-btn" onClick={loadStatistics}>
              🔄 İstatistikleri Yenile
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default DesktopLoadCellApp;
