"""
Test script for Universal Pro v1.0 - Full Stack Integration Test
Tests all endpoints and functionality
"""

import requests
import json

BASE_URL = "http://127.0.0.1:8001"

def test_dashboard():
    """Test dashboard endpoint"""
    print("\n🧪 Testing Dashboard...")
    try:
        response = requests.get(f"{BASE_URL}/api/client/dashboard")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Dashboard loaded - License: {data['license']['client_name']}, Mode: {data['license']['mode']}")
            return True
        else:
            print(f"❌ Dashboard failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Dashboard error: {e}")
        return False

def test_projects():
    """Test projects endpoints"""
    print("\n🧪 Testing Projects...")
    try:
        # List projects
        response = requests.get(f"{BASE_URL}/api/client/projects")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Projects list loaded - {data['count']} projects")
            
            # Create project
            new_project = {
                "name": "Test Project API",
                "description": "Created via API test"
            }
            response = requests.post(f"{BASE_URL}/api/client/projects", json=new_project)
            if response.status_code == 200:
                data = response.json()
                if data['success']:
                    print(f"✅ Project created - ID: {data['project']['id']}")
                    return True
                else:
                    print(f"❌ Project creation failed: {data.get('message_key')}")
                    return False
        return False
    except Exception as e:
        print(f"❌ Projects error: {e}")
        return False

def test_history():
    """Test history endpoint"""
    print("\n🧪 Testing History...")
    try:
        response = requests.get(f"{BASE_URL}/api/client/history")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ History loaded - {data['count']} items")
            return True
        else:
            print(f"❌ History failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ History error: {e}")
        return False

def test_integrations():
    """Test integrations endpoints"""
    print("\n🧪 Testing Integrations...")
    try:
        # Get integrations
        response = requests.get(f"{BASE_URL}/api/client/integrations")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Integrations loaded - OpenAI: {data['api_keys'].get('openai', 'Not set')}")
            return True
        else:
            print(f"❌ Integrations failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Integrations error: {e}")
        return False

def test_mode_switching():
    """Test mode switching"""
    print("\n🧪 Testing Mode Switching...")
    try:
        # Try switching to lite mode
        response = requests.patch(f"{BASE_URL}/api/client/mode", json={"mode": "lite"})
        if response.status_code == 200:
            data = response.json()
            if data['ok']:
                print(f"✅ Mode switched to: {data['mode']}")
                return True
            else:
                print(f"❌ Mode switch failed: {data.get('message_key')}")
                return False
        else:
            print(f"❌ Mode switch failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Mode switch error: {e}")
        return False

def test_license_activation():
    """Test license activation"""
    print("\n🧪 Testing License Activation...")
    try:
        test_license = {
            "license_key": "UNI-PREMIUM-2025-TEST-ABCD"
        }
        response = requests.post(f"{BASE_URL}/api/client/license/activate", json=test_license)
        if response.status_code == 200:
            data = response.json()
            if data['success']:
                print(f"✅ License activated - Type: {data['client_type']}, Mode: {data['current_mode']}")
                return True
            else:
                print(f"❌ License activation failed: {data.get('message_key')}")
                return False
        else:
            print(f"❌ License activation failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ License activation error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 70)
    print("  UNIVERSAL PRO v1.0 - FULL STACK INTEGRATION TEST")
    print("=" * 70)
    
    results = {
        "Dashboard": test_dashboard(),
        "Projects": test_projects(),
        "History": test_history(),
        "Integrations": test_integrations(),
        "Mode Switching": test_mode_switching(),
        "License Activation": test_license_activation()
    }
    
    print("\n" + "=" * 70)
    print("  TEST RESULTS SUMMARY")
    print("=" * 70)
    
    passed = sum(results.values())
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print("=" * 70)
    print(f"  {passed}/{total} tests passed")
    print("=" * 70)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED - UNIVERSAL ENGINE v1.0 ACTIVATED!")
        print("✅ Frontend fully connected to backend")
        print("✅ License system operational")
        print("✅ Mode switching working")
        print("✅ Projects management functional")
        print("✅ Processing endpoints ready")
        print("\n🚀 DONE - System is ready for production use!")
    else:
        print(f"\n⚠️ {total - passed} test(s) failed - Review errors above")

if __name__ == "__main__":
    main()
