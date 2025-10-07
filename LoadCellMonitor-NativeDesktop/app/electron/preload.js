/**
 * Preload script for Load Cell Monitor Pro
 * Provides secure IPC communication between renderer and main process
 */

const { contextBridge, ipcRenderer } = require('electron');

// Expose protected methods that allow the renderer process to use
// the ipcRenderer without exposing the entire object
contextBridge.exposeInMainWorld('electronAPI', {
  // Backend API calls
  apiCall: (endpoint, method = 'GET', data = null) => {
    return ipcRenderer.invoke('api-call', { endpoint, method, data });
  },

  // Serial port operations
  getSerialPorts: () => ipcRenderer.invoke('get-serial-ports'),
  connectSerial: (port, baudrate) => ipcRenderer.invoke('connect-serial', { port, baudrate }),
  disconnectSerial: () => ipcRenderer.invoke('disconnect-serial'),
  getSerialStatus: () => ipcRenderer.invoke('get-serial-status'),

  // System operations
  showSaveDialog: (options) => ipcRenderer.invoke('show-save-dialog', options),
  showOpenDialog: (options) => ipcRenderer.invoke('show-open-dialog', options),
  
  // Window operations
  minimizeWindow: () => ipcRenderer.invoke('minimize-window'),
  maximizeWindow: () => ipcRenderer.invoke('maximize-window'),
  closeWindow: () => ipcRenderer.invoke('close-window'),

  // Real-time data
  onWeightData: (callback) => {
    ipcRenderer.on('weight-data', callback);
    return () => ipcRenderer.removeListener('weight-data', callback);
  },

  // System info
  getSystemInfo: () => ipcRenderer.invoke('get-system-info'),
  
  // File operations
  saveFile: (filePath, data) => ipcRenderer.invoke('save-file', { filePath, data }),
  
  // Notifications
  showNotification: (title, body) => ipcRenderer.invoke('show-notification', { title, body })
});

// Platform information
contextBridge.exposeInMainWorld('platform', {
  isWindows: process.platform === 'win32',
  isMac: process.platform === 'darwin',
  isLinux: process.platform === 'linux',
  arch: process.arch,
  version: process.version
});

console.log('Load Cell Monitor Pro preload script loaded');
