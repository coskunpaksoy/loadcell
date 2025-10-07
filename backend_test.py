import requests
import sys
import json
import time
from datetime import datetime

class LoadCellAPITester:
    def __init__(self, base_url="https://force-measure.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, params=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if endpoint else f"{self.api_url}/"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, params=params)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, params=params)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2, default=str)}")
                    return True, response_data
                except:
                    print(f"   Response: {response.text[:200]}...")
                    return True, response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_current_reading(self):
        """Test current weight reading"""
        success, response = self.run_test("Current Weight Reading", "GET", "reading/current", 200)
        if success:
            required_fields = ['weight', 'unit', 'timestamp', 'raw_value', 'min_weight', 'max_weight']
            for field in required_fields:
                if field not in response:
                    print(f"❌ Missing required field: {field}")
                    return False
            print(f"✅ All required fields present in response")
        return success

    def test_tare_function(self):
        """Test tare (zero) function"""
        success, response = self.run_test("Tare Function", "POST", "tare", 200)
        if success and 'tare_weight' in response:
            print(f"✅ Tare set successfully: {response['tare_weight']}")
        return success

    def test_calibration(self):
        """Test calibration with known weight"""
        known_weight = 50.0
        success, response = self.run_test(
            "Calibration Function", 
            "POST", 
            "calibrate", 
            200,
            params={"known_weight": known_weight}
        )
        if success:
            required_fields = ['calibration_factor', 'known_weight', 'raw_reading']
            for field in required_fields:
                if field not in response:
                    print(f"❌ Missing calibration field: {field}")
                    return False
            print(f"✅ Calibration successful with factor: {response['calibration_factor']}")
        return success

    def test_alarm_settings_get(self):
        """Test getting alarm settings"""
        success, response = self.run_test("Get Alarm Settings", "GET", "settings/alarm", 200)
        if success:
            required_fields = ['min_weight', 'max_weight', 'enabled']
            for field in required_fields:
                if field not in response:
                    print(f"❌ Missing alarm setting field: {field}")
                    return False
            print(f"✅ Alarm settings retrieved successfully")
        return success

    def test_alarm_settings_post(self):
        """Test setting alarm settings"""
        params = {
            "min_weight": 10.0,
            "max_weight": 80.0,
            "enabled": True
        }
        success, response = self.run_test(
            "Set Alarm Settings", 
            "POST", 
            "settings/alarm", 
            200,
            params=params
        )
        return success

    def test_statistics(self):
        """Test statistics endpoint"""
        success, response = self.run_test("Statistics", "GET", "statistics", 200, params={"hours": 24})
        if success and isinstance(response, dict):
            if 'message' in response and response['message'] == "No data available":
                print(f"✅ No data available (expected for new system)")
                return True
            else:
                expected_fields = ['total_readings', 'average_weight', 'min_weight', 'max_weight', 'current_weight']
                for field in expected_fields:
                    if field not in response:
                        print(f"❌ Missing statistics field: {field}")
                        return False
                print(f"✅ Statistics retrieved successfully")
        return success

    def test_reading_history(self):
        """Test reading history endpoint"""
        success, response = self.run_test("Reading History", "GET", "readings/history", 200, params={"hours": 24})
        if success:
            if isinstance(response, list):
                print(f"✅ History retrieved: {len(response)} readings")
            else:
                print(f"❌ Expected list, got {type(response)}")
                return False
        return success

    def test_csv_export(self):
        """Test CSV export endpoint"""
        print(f"\n🔍 Testing CSV Export...")
        url = f"{self.api_url}/export/csv?hours=24"
        
        try:
            response = requests.get(url)
            self.tests_run += 1
            
            if response.status_code == 200:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                print(f"   Content-Type: {response.headers.get('content-type', 'N/A')}")
                print(f"   Content-Disposition: {response.headers.get('content-disposition', 'N/A')}")
                print(f"   Response size: {len(response.content)} bytes")
                
                # Check if it's actually CSV content
                content = response.text
                if 'Timestamp' in content and 'Weight' in content:
                    print(f"✅ CSV content appears valid")
                    return True
                else:
                    print(f"❌ CSV content may be invalid")
                    print(f"   First 200 chars: {content[:200]}")
                    return False
            else:
                print(f"❌ Failed - Status: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.tests_run += 1
            return False

    def test_system_info_get(self):
        """Test getting system information"""
        success, response = self.run_test("Get System Info", "GET", "settings/system", 200)
        if success:
            expected_fields = ['part_number', 'serial_number', 'date_time', 'operator']
            for field in expected_fields:
                if field not in response:
                    print(f"❌ Missing system info field: {field}")
                    return False
            print(f"✅ System info retrieved successfully")
        return success

    def test_system_info_post(self):
        """Test setting system information"""
        test_data = {
            "part_number": "TEST-PART-001",
            "serial_number": "SN-123456789",
            "date_time": "2024-01-15T10:30:00",
            "operator": "Test Operator"
        }
        success, response = self.run_test(
            "Set System Info", 
            "POST", 
            "settings/system", 
            200,
            data=test_data
        )
        if success and 'data' in response:
            # Verify the data was set correctly
            for key, value in test_data.items():
                if response['data'].get(key) != value:
                    print(f"❌ System info field {key} not set correctly")
                    return False
            print(f"✅ System info set successfully")
        return success

    def test_serial_ports(self):
        """Test getting available serial ports"""
        success, response = self.run_test("Get Serial Ports", "GET", "serial/ports", 200)
        if success:
            if 'ports' in response:
                print(f"✅ Serial ports endpoint working, found {len(response['ports'])} ports")
                return True
            else:
                print(f"❌ Missing 'ports' field in response")
                return False
        return success

    def test_serial_status(self):
        """Test getting serial connection status"""
        success, response = self.run_test("Get Serial Status", "GET", "serial/status", 200)
        if success:
            expected_fields = ['connected']
            for field in expected_fields:
                if field not in response:
                    print(f"❌ Missing serial status field: {field}")
                    return False
            print(f"✅ Serial status retrieved: Connected={response.get('connected', False)}")
        return success

    def test_serial_connect(self):
        """Test serial connection (will fail without real port, but should handle gracefully)"""
        success, response = self.run_test(
            "Serial Connect", 
            "POST", 
            "serial/connect", 
            200,
            params={"port": "COM1", "baudrate": 9600}
        )
        if success:
            # Should return connection status even if failed
            if 'connected' in response:
                print(f"✅ Serial connect endpoint working (Connected: {response['connected']})")
                return True
            else:
                print(f"❌ Missing 'connected' field in response")
                return False
        return success

    def test_serial_disconnect(self):
        """Test serial disconnection"""
        success, response = self.run_test("Serial Disconnect", "POST", "serial/disconnect", 200)
        if success:
            if 'connected' in response:
                print(f"✅ Serial disconnect endpoint working")
                return True
            else:
                print(f"✅ Serial disconnect successful (basic response)")
                return True
        return success

    def test_serial_command(self):
        """Test sending serial command"""
        success, response = self.run_test(
            "Serial Command", 
            "POST", 
            "serial/command", 
            200,
            params={"command": "TEST"}
        )
        if success:
            if 'success' in response:
                print(f"✅ Serial command endpoint working (Success: {response['success']})")
                return True
            else:
                print(f"❌ Missing 'success' field in response")
                return False
        return success

def main():
    print("🚀 Starting Load Cell Monitoring System API Tests")
    print("=" * 60)
    
    # Initialize tester with public URL
    tester = LoadCellAPITester("https://force-measure.preview.emergentagent.com")
    
    # Run all tests - Original 9 + New 5 = 14 total tests
    tests = [
        # Original 9 endpoints
        tester.test_root_endpoint,
        tester.test_current_reading,
        tester.test_tare_function,
        tester.test_calibration,
        tester.test_alarm_settings_get,
        tester.test_alarm_settings_post,
        tester.test_statistics,
        tester.test_reading_history,
        tester.test_csv_export,
        
        # New 5 endpoints
        tester.test_system_info_get,
        tester.test_system_info_post,
        tester.test_serial_ports,
        tester.test_serial_status,
        tester.test_serial_connect,
        tester.test_serial_disconnect,
        tester.test_serial_command
    ]
    
    print(f"\n📋 Running {len(tests)} API tests...")
    print("   - Original 9 endpoints from previous tests")
    print("   - New 5 serial endpoints + 2 system info endpoints")
    
    for test in tests:
        try:
            test()
            time.sleep(0.5)  # Small delay between tests
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
    
    # Print final results
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All API tests passed!")
        return 0
    else:
        print(f"⚠️  {tester.tests_run - tester.tests_passed} tests failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())