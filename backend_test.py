#!/usr/bin/env python3
"""
Comprehensive Backend API Testing for Kerala Sustainable Farming Platform
Tests all authentication, quest management, AI integration, and gamification features
"""

import asyncio
import aiohttp
import json
import os
from datetime import datetime, date
from typing import Dict, Any, Optional
import sys

# Get backend URL from frontend .env file
def get_backend_url():
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    return line.split('=', 1)[1].strip()
    except FileNotFoundError:
        pass
    return "http://localhost:8001"

BASE_URL = get_backend_url() + "/api"

class APITester:
    def __init__(self):
        self.session = None
        self.auth_token = None
        self.user_id = None
        self.test_results = []
        self.quest_id = None
        import time
        self.timestamp = str(int(time.time()))
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def log_result(self, test_name: str, success: bool, message: str, details: Any = None):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}: {message}")
        
        self.test_results.append({
            "test": test_name,
            "success": success,
            "message": message,
            "details": details
        })
    
    async def make_request(self, method: str, endpoint: str, data: Dict = None, headers: Dict = None) -> tuple:
        """Make HTTP request and return (success, response_data, status_code)"""
        url = f"{BASE_URL}{endpoint}"
        
        # Add auth header if available
        if self.auth_token and headers is None:
            headers = {"Authorization": f"Bearer {self.auth_token}"}
        elif self.auth_token and headers:
            headers["Authorization"] = f"Bearer {self.auth_token}"
        
        try:
            async with self.session.request(method, url, json=data, headers=headers) as response:
                try:
                    response_data = await response.json()
                except:
                    response_data = await response.text()
                
                return response.status < 400, response_data, response.status
        except Exception as e:
            return False, str(e), 0
    
    async def test_health_check(self):
        """Test basic health check endpoint"""
        success, data, status = await self.make_request("GET", "/health")
        
        if success and isinstance(data, dict) and "status" in data:
            self.log_result("Health Check", True, f"API is healthy - {data.get('status')}")
        else:
            self.log_result("Health Check", False, f"Health check failed: {data}")
    
    async def test_user_registration(self):
        """Test user registration with Kerala farmer profile"""
        # Create realistic Kerala farmer data with unique timestamp
        import time
        timestamp = str(int(time.time()))
        registration_data = {
            "username": f"ravi_farmer_kochi_{timestamp}",
            "email": f"ravi.farmer.{timestamp}@gmail.com",
            "password": "SecurePass123!",
            "full_name": "Ravi Krishnan",
            "age": 35,
            "date_of_birth": "1989-03-15T00:00:00",
            "phone": "+91-9876543210",
            "farm_location": "Ernakulam District, Kerala",
            "farm_size": 2.5,
            "primary_crops": ["coconut", "pepper", "banana"],
            "farming_experience": 12
        }
        
        success, data, status = await self.make_request("POST", "/auth/register", registration_data)
        
        if success and isinstance(data, dict) and "access_token" in data:
            self.auth_token = data["access_token"]
            self.user_id = data["user"]["id"]
            self.log_result("User Registration", True, f"User registered successfully - ID: {self.user_id}")
        else:
            self.log_result("User Registration", False, f"Registration failed: {data}")
    
    async def test_user_login(self):
        """Test user login functionality"""
        login_data = {
            "username": f"ravi_farmer_kochi_{timestamp}",
            "password": "SecurePass123!"
        }
        
        success, data, status = await self.make_request("POST", "/auth/login", login_data)
        
        if success and isinstance(data, dict) and "access_token" in data:
            # Update token in case registration didn't work
            if not self.auth_token:
                self.auth_token = data["access_token"]
                self.user_id = data["user"]["id"]
            self.log_result("User Login", True, "Login successful")
        else:
            self.log_result("User Login", False, f"Login failed: {data}")
    
    async def test_get_current_user(self):
        """Test getting current user profile"""
        if not self.auth_token:
            self.log_result("Get Current User", False, "No auth token available")
            return
        
        success, data, status = await self.make_request("GET", "/auth/me")
        
        if success and isinstance(data, dict) and "username" in data:
            self.log_result("Get Current User", True, f"Retrieved user profile for {data.get('username')}")
        else:
            self.log_result("Get Current User", False, f"Failed to get user profile: {data}")
    
    async def test_get_all_quests(self):
        """Test fetching all available quests"""
        if not self.auth_token:
            self.log_result("Get All Quests", False, "No auth token available")
            return
        
        success, data, status = await self.make_request("GET", "/quests")
        
        if success and isinstance(data, list) and len(data) > 0:
            # Store first quest ID for later tests
            self.quest_id = data[0]["id"]
            self.log_result("Get All Quests", True, f"Retrieved {len(data)} quests")
        else:
            self.log_result("Get All Quests", False, f"Failed to get quests: {data}")
    
    async def test_get_quests_with_filters(self):
        """Test quest filtering by category and difficulty"""
        if not self.auth_token:
            self.log_result("Quest Filtering", False, "No auth token available")
            return
        
        # Test category filter
        success, data, status = await self.make_request("GET", "/quests?category=soil_health")
        
        if success and isinstance(data, list):
            self.log_result("Quest Category Filter", True, f"Retrieved {len(data)} soil health quests")
        else:
            self.log_result("Quest Category Filter", False, f"Category filter failed: {data}")
        
        # Test difficulty filter
        success, data, status = await self.make_request("GET", "/quests?difficulty=beginner")
        
        if success and isinstance(data, list):
            self.log_result("Quest Difficulty Filter", True, f"Retrieved {len(data)} beginner quests")
        else:
            self.log_result("Quest Difficulty Filter", False, f"Difficulty filter failed: {data}")
    
    async def test_start_quest(self):
        """Test starting a quest"""
        if not self.auth_token or not self.quest_id:
            self.log_result("Start Quest", False, "No auth token or quest ID available")
            return
        
        success, data, status = await self.make_request("POST", f"/quests/{self.quest_id}/start")
        
        if success and isinstance(data, dict) and "user_id" in data:
            self.log_result("Start Quest", True, f"Quest started successfully - Status: {data.get('status')}")
        else:
            self.log_result("Start Quest", False, f"Failed to start quest: {data}")
    
    async def test_update_quest_progress(self):
        """Test updating quest progress"""
        if not self.auth_token or not self.quest_id:
            self.log_result("Update Quest Progress", False, "No auth token or quest ID available")
            return
        
        progress_data = {
            "progress_percentage": 50.0,
            "notes": "Completed composting pit setup. Added kitchen waste and dry leaves as instructed.",
            "evidence_photos": []
        }
        
        success, data, status = await self.make_request("PUT", f"/quests/{self.quest_id}/progress", progress_data)
        
        if success and isinstance(data, dict) and "progress_percentage" in data:
            self.log_result("Update Quest Progress", True, f"Progress updated to {data.get('progress_percentage')}%")
        else:
            self.log_result("Update Quest Progress", False, f"Failed to update progress: {data}")
    
    async def test_get_my_quests(self):
        """Test getting user's active quests"""
        if not self.auth_token:
            self.log_result("Get My Quests", False, "No auth token available")
            return
        
        success, data, status = await self.make_request("GET", "/my-quests")
        
        if success and isinstance(data, list):
            self.log_result("Get My Quests", True, f"Retrieved {len(data)} user quests")
        else:
            self.log_result("Get My Quests", False, f"Failed to get user quests: {data}")
    
    async def test_ai_recommendations(self):
        """Test AI-powered farming recommendations"""
        if not self.auth_token:
            self.log_result("AI Recommendations", False, "No auth token available")
            return
        
        success, data, status = await self.make_request("GET", "/recommendations")
        
        if success and isinstance(data, list):
            if len(data) > 0 and "recommendation_text" in data[0]:
                self.log_result("AI Recommendations", True, f"Generated {len(data)} AI recommendations")
            else:
                self.log_result("AI Recommendations", False, "AI returned empty or invalid recommendations")
        else:
            self.log_result("AI Recommendations", False, f"AI recommendations failed: {data}")
    
    async def test_personalized_quests(self):
        """Test AI-generated personalized quests"""
        if not self.auth_token:
            self.log_result("Personalized Quests", False, "No auth token available")
            return
        
        success, data, status = await self.make_request("GET", "/quests/personalized")
        
        if success and isinstance(data, list):
            if len(data) > 0:
                self.log_result("Personalized Quests", True, f"Generated {len(data)} personalized quests")
            else:
                self.log_result("Personalized Quests", False, "AI returned no personalized quests")
        else:
            self.log_result("Personalized Quests", False, f"Personalized quests failed: {data}")
    
    async def test_leaderboard(self):
        """Test leaderboard functionality"""
        if not self.auth_token:
            self.log_result("Leaderboard", False, "No auth token available")
            return
        
        success, data, status = await self.make_request("GET", "/leaderboard")
        
        if success and isinstance(data, dict) and "leaderboard" in data:
            leaderboard = data["leaderboard"]
            self.log_result("Leaderboard", True, f"Retrieved leaderboard with {len(leaderboard)} entries")
        else:
            self.log_result("Leaderboard", False, f"Leaderboard failed: {data}")
    
    async def test_leaderboard_with_location_filter(self):
        """Test leaderboard with district filtering"""
        if not self.auth_token:
            self.log_result("Leaderboard Location Filter", False, "No auth token available")
            return
        
        success, data, status = await self.make_request("GET", "/leaderboard?location_filter=Ernakulam")
        
        if success and isinstance(data, dict) and "leaderboard" in data:
            self.log_result("Leaderboard Location Filter", True, "Location-filtered leaderboard working")
        else:
            self.log_result("Leaderboard Location Filter", False, f"Location filter failed: {data}")
    
    async def test_dashboard_data(self):
        """Test dashboard data aggregation"""
        if not self.auth_token:
            self.log_result("Dashboard Data", False, "No auth token available")
            return
        
        success, data, status = await self.make_request("GET", "/dashboard")
        
        if success and isinstance(data, dict):
            required_fields = ["user_profile", "active_quests", "sustainability_progress", "leaderboard_position"]
            has_all_fields = all(field in data for field in required_fields)
            
            if has_all_fields:
                self.log_result("Dashboard Data", True, "Dashboard data complete with all sections")
            else:
                missing = [f for f in required_fields if f not in data]
                self.log_result("Dashboard Data", False, f"Dashboard missing fields: {missing}")
        else:
            self.log_result("Dashboard Data", False, f"Dashboard data failed: {data}")
    
    async def test_unauthorized_access(self):
        """Test that protected endpoints require authentication"""
        # Make request without any authorization header
        success, data, status = await self.make_request("GET", "/auth/me", headers={})
        
        if not success and status == 401:
            self.log_result("Unauthorized Access Protection", True, "Protected endpoints properly secured")
        else:
            self.log_result("Unauthorized Access Protection", False, "Protected endpoints not properly secured")
    
    def print_summary(self):
        """Print test summary"""
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results if result["success"])
        failed_tests = total_tests - passed_tests
        
        print("\n" + "="*60)
        print("KERALA SUSTAINABLE FARMING PLATFORM - BACKEND TEST SUMMARY")
        print("="*60)
        print(f"Total Tests: {total_tests}")
        print(f"Passed: {passed_tests}")
        print(f"Failed: {failed_tests}")
        print(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        if failed_tests > 0:
            print("\nFAILED TESTS:")
            for result in self.test_results:
                if not result["success"]:
                    print(f"❌ {result['test']}: {result['message']}")
        
        print("\n" + "="*60)
        
        return passed_tests, failed_tests

async def run_all_tests():
    """Run comprehensive backend API tests"""
    print("Starting Kerala Sustainable Farming Platform Backend Tests...")
    print(f"Testing against: {BASE_URL}")
    print("="*60)
    
    async with APITester() as tester:
        # Basic connectivity
        await tester.test_health_check()
        
        # Authentication flow
        await tester.test_user_registration()
        await tester.test_user_login()
        await tester.test_get_current_user()
        await tester.test_unauthorized_access()
        
        # Quest management
        await tester.test_get_all_quests()
        await tester.test_get_quests_with_filters()
        await tester.test_start_quest()
        await tester.test_update_quest_progress()
        await tester.test_get_my_quests()
        
        # AI integration
        await tester.test_ai_recommendations()
        await tester.test_personalized_quests()
        
        # Gamification features
        await tester.test_leaderboard()
        await tester.test_leaderboard_with_location_filter()
        await tester.test_dashboard_data()
        
        # Print results
        passed, failed = tester.print_summary()
        
        return passed, failed

if __name__ == "__main__":
    try:
        passed, failed = asyncio.run(run_all_tests())
        sys.exit(0 if failed == 0 else 1)
    except Exception as e:
        print(f"Test execution failed: {e}")
        sys.exit(1)