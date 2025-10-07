#!/usr/bin/env node
/**
 * Windows Build and Installer Creation Script
 * Creates a standalone Windows executable with installer
 */

const { execSync } = require('child_process');
const fs = require('fs');
const path = require('path');

console.log('🚀 Starting Windows Build Process for Load Cell Monitor Pro...\n');

// Check if we're on the right platform
if (process.platform !== 'linux' && process.platform !== 'win32') {
  console.error('❌ This build script is designed for Linux or Windows environments');
  process.exit(1);
}

try {
  // Step 1: Install dependencies if needed
  console.log('📦 Installing Node.js dependencies...');
  execSync('yarn install', { stdio: 'inherit', cwd: __dirname });
  
  // Step 2: Build React frontend
  console.log('\n🔨 Building React frontend...');
  execSync('yarn --cwd frontend build', { stdio: 'inherit', cwd: __dirname });
  
  // Step 3: Install Python dependencies
  console.log('\n🐍 Installing Python dependencies...');
  execSync('pip install -r backend/requirements.txt', { stdio: 'inherit', cwd: __dirname });
  
  // Step 4: Create Electron build
  console.log('\n⚡ Creating Electron application...');
  execSync('yarn dist-win', { stdio: 'inherit', cwd: __dirname });
  
  // Step 5: Check output
  const distPath = path.join(__dirname, 'dist');
  if (fs.existsSync(distPath)) {
    const files = fs.readdirSync(distPath);
    const installer = files.find(file => file.endsWith('.exe'));
    
    if (installer) {
      console.log('\n✅ Build completed successfully!');
      console.log(`📁 Output directory: ${distPath}`);
      console.log(`💾 Installer file: ${installer}`);
      console.log(`📊 File size: ${Math.round(fs.statSync(path.join(distPath, installer)).size / 1024 / 1024)} MB`);
      
      console.log('\n🎉 Load Cell Monitor Pro Windows installer is ready!');
      console.log('\n📋 Installation Instructions:');
      console.log('1. Copy the installer to your Windows machine');
      console.log('2. Run as Administrator');
      console.log('3. Follow the installation wizard');
      console.log('4. Launch from Desktop shortcut or Start Menu');
      
      console.log('\n🔧 System Requirements:');
      console.log('- Windows 10/11 (64-bit)');
      console.log('- 2GB RAM minimum');
      console.log('- 500MB disk space');
      console.log('- RS232 Serial Port (for hardware connection)');
      
    } else {
      console.error('❌ Installer file not found in dist directory');
      process.exit(1);
    }
  } else {
    console.error('❌ Build output directory not found');
    process.exit(1);
  }
  
} catch (error) {
  console.error('\n❌ Build failed:', error.message);
  console.log('\n🔍 Troubleshooting tips:');
  console.log('1. Ensure all dependencies are installed');
  console.log('2. Check Python and Node.js versions');
  console.log('3. Verify electron-builder configuration');
  process.exit(1);
}
