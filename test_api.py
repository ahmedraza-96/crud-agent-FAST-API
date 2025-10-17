#!/usr/bin/env python3
"""
Simple test script to verify the AI Agent API functionality.
Run this script after starting the API server to test all endpoints.
"""

import asyncio
import httpx
import json
import sys

BASE_URL = "http://localhost:8000"

async def test_api():
    """Test all API endpoints."""
    async with httpx.AsyncClient() as client:
        print("🧪 Testing AI Agent API...")
        print("=" * 50)

        # Test 1: Health check
        print("1. Testing health check...")
        try:
            response = await client.get(f"{BASE_URL}/health")
            if response.status_code == 200:
                print("✅ Health check passed")
                print(f"   Response: {response.json()}")
            else:
                print(f"❌ Health check failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Health check error: {e}")
            return False

        print()

        # Test 2: Create a record
        print("2. Testing record creation...")
        test_record = {
            "name": "Test Record",
            "description": "This is a test record created by the test script",
            "data": {
                "category": "test",
                "priority": "medium",
                "tags": ["python", "api", "test"]
            }
        }

        try:
            response = await client.post(f"{BASE_URL}/add", json=test_record)
            if response.status_code == 200:
                result = response.json()
                print("✅ Record creation passed")
                print(f"   Created record ID: {result['data']['record_id']}")

                # Store the record ID for later tests
                record_id = result['data']['record_id']
                print(f"   Stored record ID: {record_id}")
            else:
                print(f"❌ Record creation failed: {response.status_code}")
                print(f"   Response: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Record creation error: {e}")
            return False

        print()

        # Test 3: Get the created record
        print("3. Testing get record by ID...")
        try:
            response = await client.get(f"{BASE_URL}/records/{record_id}")
            if response.status_code == 200:
                record = response.json()
                print("✅ Get record passed")
                print(f"   Retrieved record: {record['name']}")
                print(f"   Description: {record['description']}")
            else:
                print(f"❌ Get record failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Get record error: {e}")
            return False

        print()

        # Test 4: Update the record
        print("4. Testing record update...")
        update_data = {
            "name": "Updated Test Record",
            "description": "This record has been updated by the test script",
            "data": {
                "category": "test",
                "priority": "high",
                "tags": ["python", "api", "test", "updated"]
            }
        }

        try:
            response = await client.put(f"{BASE_URL}/update/{record_id}", json=update_data)
            if response.status_code == 200:
                result = response.json()
                print("✅ Record update passed")
                print(f"   Updated record: {result['data']['record']['name']}")
            else:
                print(f"❌ Record update failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Record update error: {e}")
            return False

        print()

        # Test 5: Get all records
        print("5. Testing get all records...")
        try:
            response = await client.get(f"{BASE_URL}/records?page=1&per_page=10")
            if response.status_code == 200:
                records = response.json()
                print("✅ Get all records passed")
                print(f"   Retrieved {len(records)} record(s)")
                for record in records:
                    print(f"   - {record['name']}")
            else:
                print(f"❌ Get all records failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Get all records error: {e}")
            return False

        print()

        # Test 6: Get records count
        print("6. Testing records count...")
        try:
            response = await client.get(f"{BASE_URL}/records/count")
            if response.status_code == 200:
                result = response.json()
                print("✅ Records count passed")
                print(f"   Total records: {result['total']}")
            else:
                print(f"❌ Records count failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Records count error: {e}")
            return False

        print()

        # Test 7: Delete the record
        print("7. Testing record deletion...")
        try:
            response = await client.delete(f"{BASE_URL}/delete/{record_id}")
            if response.status_code == 200:
                result = response.json()
                print("✅ Record deletion passed")
                print(f"   Deleted record ID: {result['data']['record_id']}")
            else:
                print(f"❌ Record deletion failed: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Record deletion error: {e}")
            return False

        print()
        print("🎉 All tests passed! API is working correctly.")
        print("=" * 50)
        return True

def main():
    """Main function to run the tests."""
    print("AI Agent API Test Script")
    print("=" * 50)
    print(f"Testing API at: {BASE_URL}")
    print("Make sure the API server is running before running this script.")
    print()

    # Check if API is accessible
    try:
        asyncio.run(test_api())
    except KeyboardInterrupt:
        print("\n🛑 Test interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        print("Make sure:")
        print("1. MongoDB is running")
        print("2. API server is started (uvicorn app.main:app --reload)")
        print("3. Environment variables are set correctly")
        sys.exit(1)

if __name__ == "__main__":
    main()
