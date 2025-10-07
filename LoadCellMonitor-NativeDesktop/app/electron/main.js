const { app, BrowserWindow, Menu, dialog, shell, ipcMain } = require('electron');
const path = require('path');
const isDev = require('electron-is-dev');
const { spawn } = require('child_process');
const treeKill = require('tree-kill');
const axios = require('axios');

let mainWindow;
let backendProcess = null;

// Backend management
function startBackend() {
  console.log('Starting backend server...');
  
  const pythonCmd = process.platform === 'win32' ? 'python' : 'python3';
  const backendPath = isDev 
    ? path.join(__dirname, '..', 'backend') 
    : path.join(process.resourcesPath, 'backend');
  
  const serverPath = path.join(backendPath, 'server.py');
  
  backendProcess = spawn(pythonCmd, ['-m', 'uvicorn', 'server:app', '--host', '0.0.0.0', '--port', '8001'], {
    cwd: backendPath,
    stdio: isDev ? 'inherit' : 'pipe'
  });

  backendProcess.on('error', (err) => {
    console.error('Failed to start backend:', err);
    dialog.showErrorBox('Backend Error', `Failed to start backend server: ${err.message}`);
  });

  backendProcess.on('exit', (code, signal) => {
    console.log(`Backend process exited with code ${code} and signal ${signal}`);
  });

  // Give backend time to start
  return new Promise((resolve) => {
    setTimeout(() => {
      resolve();
    }, 3000);
  });
}

function stopBackend() {
  if (backendProcess) {
    console.log('Stopping backend server...');
    if (process.platform === 'win32') {
      treeKill(backendProcess.pid, 'SIGKILL');
    } else {
      backendProcess.kill('SIGTERM');
    }
    backendProcess = null;
  }
}

async function createWindow() {
  // Start backend first
  await startBackend();

  // Create native desktop window
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1000,
    minHeight: 700,
    icon: path.join(__dirname, 'assets', 'icon.png'),
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      enableRemoteModule: false,
      webSecurity: true,
      preload: path.join(__dirname, 'preload.js')
    },
    show: false,
    titleBarStyle: 'default',
    frame: true, // Native Windows frame
    autoHideMenuBar: false, // Show menu bar
    resizable: true,
    maximizable: true,
    minimizable: true,
    closable: true,
    fullscreenable: true,
    title: 'Load Cell Monitor Pro v1.0'
  });

  // Load app
  const startUrl = isDev 
    ? 'http://localhost:3000' 
    : `file://${path.join(__dirname, '../frontend/build/index.html')}`;

  await mainWindow.loadURL(startUrl);

  // Show window when ready
  mainWindow.once('ready-to-show', () => {
    mainWindow.show();
    
    // Start real-time data broadcasting
    startWeightDataBroadcast();
    
    if (isDev) {
      mainWindow.webContents.openDevTools();
    }
  });

  // Handle window closed
  mainWindow.on('closed', () => {
    stopWeightDataBroadcast();
    mainWindow = null;
  });

  // Handle external links
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: 'deny' };
  });
}

// Create application menu
function createMenu() {
  const template = [
    {
      label: 'Dosya',
      submenu: [
        {
          label: 'Yenile',
          accelerator: 'CmdOrCtrl+R',
          click: () => {
            if (mainWindow) {
              mainWindow.reload();
            }
          }
        },
        { type: 'separator' },
        {
          label: 'Çıkış',
          accelerator: process.platform === 'darwin' ? 'Cmd+Q' : 'Ctrl+Q',
          click: () => {
            app.quit();
          }
        }
      ]
    },
    {
      label: 'Görünüm',
      submenu: [
        {
          label: 'Tam Ekran',
          accelerator: 'F11',
          click: () => {
            if (mainWindow) {
              mainWindow.setFullScreen(!mainWindow.isFullScreen());
            }
          }
        },
        {
          label: 'Geliştirici Araçları',
          accelerator: 'F12',
          click: () => {
            if (mainWindow) {
              mainWindow.webContents.toggleDevTools();
            }
          }
        }
      ]
    },
    {
      label: 'Yardım',
      submenu: [
        {
          label: 'Hakkında',
          click: () => {
            dialog.showMessageBox(mainWindow, {
              type: 'info',
              title: 'Hakkında',
              message: 'Load Cell Monitor Pro',
              detail: 'Profesyonel Load Cell İzleme Sistemi\nRS232 Serial Port Desteği\nVersiyon 1.0.0'
            });
          }
        }
      ]
    }
  ];

  const menu = Menu.buildFromTemplate(template);
  Menu.setApplicationMenu(menu);
}

// App event handlers
app.whenReady().then(() => {
  createWindow();
  createMenu();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  stopBackend();
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  stopBackend();
});

app.on('will-quit', () => {
  stopBackend();
});

// IPC Handlers for native desktop functionality
ipcMain.handle('api-call', async (event, { endpoint, method, data }) => {
  try {
    const url = `http://localhost:8001${endpoint}`;
    const config = { method, url };
    
    if (data && (method === 'POST' || method === 'PUT')) {
      config.data = data;
    } else if (data && method === 'GET') {
      config.params = data;
    }
    
    const response = await axios(config);
    return response.data;
  } catch (error) {
    console.error('API call failed:', error);
    throw error;
  }
});

ipcMain.handle('get-serial-ports', async () => {
  try {
    const response = await axios.get('http://localhost:8001/api/serial/ports');
    return response.data;
  } catch (error) {
    console.error('Failed to get serial ports:', error);
    return { ports: [] };
  }
});

ipcMain.handle('connect-serial', async (event, { port, baudrate }) => {
  try {
    const response = await axios.post('http://localhost:8001/api/serial/connect', null, {
      params: { port, baudrate }
    });
    return response.data;
  } catch (error) {
    console.error('Serial connection failed:', error);
    throw error;
  }
});

ipcMain.handle('disconnect-serial', async () => {
  try {
    const response = await axios.post('http://localhost:8001/api/serial/disconnect');
    return response.data;
  } catch (error) {
    console.error('Serial disconnection failed:', error);
    throw error;
  }
});

ipcMain.handle('get-serial-status', async () => {
  try {
    const response = await axios.get('http://localhost:8001/api/serial/status');
    return response.data;
  } catch (error) {
    console.error('Failed to get serial status:', error);
    return { connected: false };
  }
});

ipcMain.handle('show-save-dialog', async (event, options) => {
  const result = await dialog.showSaveDialog(mainWindow, options);
  return result;
});

ipcMain.handle('show-open-dialog', async (event, options) => {
  const result = await dialog.showOpenDialog(mainWindow, options);
  return result;
});

ipcMain.handle('minimize-window', () => {
  if (mainWindow) mainWindow.minimize();
});

ipcMain.handle('maximize-window', () => {
  if (mainWindow) {
    if (mainWindow.isMaximized()) {
      mainWindow.unmaximize();
    } else {
      mainWindow.maximize();
    }
  }
});

ipcMain.handle('close-window', () => {
  if (mainWindow) mainWindow.close();
});

ipcMain.handle('get-system-info', () => {
  const os = require('os');
  return {
    platform: process.platform,
    arch: process.arch,
    version: process.version,
    hostname: os.hostname(),
    username: os.userInfo().username,
    memory: Math.round(os.totalmem() / 1024 / 1024 / 1024) + ' GB'
  };
});

ipcMain.handle('save-file', async (event, { filePath, data }) => {
  const fs = require('fs').promises;
  try {
    await fs.writeFile(filePath, data, 'utf8');
    return { success: true };
  } catch (error) {
    console.error('File save failed:', error);
    return { success: false, error: error.message };
  }
});

ipcMain.handle('show-notification', (event, { title, body }) => {
  new Notification({ title, body }).show();
});

// Real-time weight data broadcasting
let weightDataInterval;
function startWeightDataBroadcast() {
  weightDataInterval = setInterval(async () => {
    try {
      const response = await axios.get('http://localhost:8001/api/reading/current');
      if (mainWindow && mainWindow.webContents) {
        mainWindow.webContents.send('weight-data', response.data);
      }
    } catch (error) {
      // Silently handle errors for real-time data
    }
  }, 500); // 2Hz update rate
}

function stopWeightDataBroadcast() {
  if (weightDataInterval) {
    clearInterval(weightDataInterval);
    weightDataInterval = null;
  }
}

// Handle certificate errors
app.on('certificate-error', (event, webContents, url, error, certificate, callback) => {
  if (url.startsWith('http://localhost')) {
    // Ignore certificate errors for localhost
    event.preventDefault();
    callback(true);
  } else {
    callback(false);
  }
});

console.log('Load Cell Monitor Pro starting...');