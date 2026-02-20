#!/usr/bin/env python3
"""
Backend API Test Suite for Chat Organizer
Tests all API endpoints with various scenarios
"""

import requests
import json
import sys
from datetime import datetime
import time

class ChatOrganizerAPITester:
    def __init__(self, base_url="http://localhost:8001"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.results = []

    def log_result(self, name, success, details="", error=None):
        """Log test result"""
        self.tests_run += 1
        if success:
            self.tests_passed += 1
            status = "✅ PASSED"
        else:
            status = "❌ FAILED"
        
        result = {
            "test": name,
            "status": success,
            "details": details,
            "error": str(error) if error else None,
            "timestamp": datetime.now().isoformat()
        }
        self.results.append(result)
        print(f"{status} - {name}: {details}")
        if error:
            print(f"    Error: {error}")

    def test_api_root(self):
        """Test API root endpoint"""
        try:
            response = requests.get(f"{self.api_url}/", timeout=10)
            success = response.status_code == 200
            data = response.json() if success else {}
            
            self.log_result(
                "API Root Endpoint",
                success,
                f"Status: {response.status_code}, Response: {data}",
                None if success else f"Expected 200, got {response.status_code}"
            )
            return success
        except Exception as e:
            self.log_result("API Root Endpoint", False, "Connection failed", e)
            return False

    def test_organize_empty_input(self):
        """Test organize endpoint with empty conversation"""
        try:
            response = requests.post(
                f"{self.api_url}/organize",
                json={"conversation": "", "use_ai": False},
                timeout=15
            )
            
            # Should return 400 for empty conversation
            success = response.status_code == 400
            error_msg = response.json().get('detail', '') if response.status_code == 400 else ''
            
            self.log_result(
                "Organize - Empty Input",
                success,
                f"Status: {response.status_code}, Error: {error_msg}",
                None if success else f"Expected 400 error, got {response.status_code}"
            )
            return success
        except Exception as e:
            self.log_result("Organize - Empty Input", False, "Request failed", e)
            return False

    def test_organize_keyword_mode(self):
        """Test organize endpoint with keyword matching mode"""
        test_conversation = """Sarah: Hey team, we need to talk about our pricing model for the new feature.
John: Yeah, I've been thinking about that. What are competitors charging?
Sarah: Most are between $29-$49 per month for similar features.
Mike: We should also discuss hiring a new developer for the backend.
John: Good point. We need someone with Python experience."""

        try:
            response = requests.post(
                f"{self.api_url}/organize",
                json={"conversation": test_conversation, "use_ai": False},
                timeout=15
            )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                has_blocks = len(data.get('blocks', [])) > 0
                has_method = 'method' in data
                method_correct = 'keyword' in data.get('method', '').lower()
                
                success = has_blocks and has_method and method_correct
                
                self.log_result(
                    "Organize - Keyword Mode",
                    success,
                    f"Status: {response.status_code}, Blocks: {len(data.get('blocks', []))}, Method: {data.get('method', 'N/A')}",
                    None if success else "Response structure invalid"
                )
            else:
                error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
                self.log_result(
                    "Organize - Keyword Mode",
                    False,
                    f"Status: {response.status_code}",
                    error_data.get('detail', 'Unknown error')
                )
            
            return success
        except Exception as e:
            self.log_result("Organize - Keyword Mode", False, "Request failed", e)
            return False

    def test_organize_ai_mode(self):
        """Test organize endpoint with AI mode"""
        test_conversation = """Sarah: Hey team, we need to talk about our pricing model for the new feature.
John: Yeah, I've been thinking about that. What are competitors charging?
Sarah: Most are between $29-$49 per month for similar features.
Mike: We should also discuss hiring a new developer for the backend."""

        try:
            response = requests.post(
                f"{self.api_url}/organize",
                json={"conversation": test_conversation, "use_ai": True},
                timeout=30  # AI calls may take longer
            )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                has_blocks = len(data.get('blocks', [])) > 0
                has_method = 'method' in data
                
                # AI mode should either use AI or fallback to keywords
                method_valid = any(term in data.get('method', '').lower() for term in ['ai', 'gpt', 'keyword'])
                
                success = has_blocks and has_method and method_valid
                
                self.log_result(
                    "Organize - AI Mode",
                    success,
                    f"Status: {response.status_code}, Blocks: {len(data.get('blocks', []))}, Method: {data.get('method', 'N/A')}",
                    None if success else "Response structure invalid"
                )
            else:
                error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
                self.log_result(
                    "Organize - AI Mode",
                    False,
                    f"Status: {response.status_code}",
                    error_data.get('detail', 'Unknown error')
                )
            
            return success
        except Exception as e:
            self.log_result("Organize - AI Mode", False, "Request failed", e)
            return False

    def test_organize_response_structure(self):
        """Test that organize response has correct structure"""
        test_conversation = "Alice: Hello there!\nBob: Hi Alice, how are you?"

        try:
            response = requests.post(
                f"{self.api_url}/organize",
                json={"conversation": test_conversation, "use_ai": False},
                timeout=15
            )
            
            success = response.status_code == 200
            if success:
                data = response.json()
                
                # Check required fields
                has_blocks = 'blocks' in data and isinstance(data['blocks'], list)
                has_method = 'method' in data and isinstance(data['method'], str)
                
                # Check block structure if blocks exist
                blocks_valid = True
                if data.get('blocks'):
                    for block in data['blocks']:
                        required_fields = ['category', 'theme', 'messages', 'keywords']
                        if not all(field in block for field in required_fields):
                            blocks_valid = False
                            break
                        
                        # Check messages structure
                        if not isinstance(block['messages'], list):
                            blocks_valid = False
                            break
                        
                        for msg in block['messages']:
                            if not all(field in msg for field in ['speaker', 'content']):
                                blocks_valid = False
                                break
                
                success = has_blocks and has_method and blocks_valid
                
                self.log_result(
                    "Organize - Response Structure",
                    success,
                    f"Has blocks: {has_blocks}, Has method: {has_method}, Blocks valid: {blocks_valid}",
                    None if success else "Response structure validation failed"
                )
            else:
                self.log_result(
                    "Organize - Response Structure",
                    False,
                    f"Status: {response.status_code}",
                    "Non-200 status code"
                )
            
            return success
        except Exception as e:
            self.log_result("Organize - Response Structure", False, "Request failed", e)
            return False

    def test_status_endpoints(self):
        """Test status check endpoints"""
        try:
            # Test POST /status
            post_response = requests.post(
                f"{self.api_url}/status",
                json={"client_name": "test_client_" + str(int(time.time()))},
                timeout=10
            )
            
            post_success = post_response.status_code == 200
            
            # Test GET /status  
            get_response = requests.get(f"{self.api_url}/status", timeout=10)
            get_success = get_response.status_code == 200
            
            overall_success = post_success and get_success
            
            self.log_result(
                "Status Endpoints",
                overall_success,
                f"POST status: {post_response.status_code}, GET status: {get_response.status_code}",
                None if overall_success else "Status endpoint tests failed"
            )
            
            return overall_success
        except Exception as e:
            self.log_result("Status Endpoints", False, "Request failed", e)
            return False

    def run_all_tests(self):
        """Run all backend tests"""
        print("🧪 Starting Chat Organizer Backend API Tests")
        print(f"Testing against: {self.base_url}")
        print("=" * 60)
        
        # Run tests in order
        tests = [
            self.test_api_root,
            self.test_organize_empty_input,
            self.test_organize_keyword_mode,
            self.test_organize_ai_mode,
            self.test_organize_response_structure,
            self.test_status_endpoints
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                print(f"❌ Test {test.__name__} crashed: {e}")
            print("-" * 40)
        
        # Print summary
        print("\n TEST SUMMARY")
        print(f"Total Tests: {self.tests_run}")
        print(f"Passed: {self.tests_passed}")
        print(f"Failed: {self.tests_run - self.tests_passed}")
        print(f"Success Rate: {(self.tests_passed/self.tests_run*100):.1f}%" if self.tests_run > 0 else "0%")
        
        return self.tests_passed == self.tests_run, self.results

def main():
    tester = ChatOrganizerAPITester()
    all_passed, results = tester.run_all_tests()
    
    # Save results to file
    results_file = f"/app/backend_test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(results_file, 'w') as f:
        json.dump({
            "summary": {
                "total_tests": tester.tests_run,
                "passed": tester.tests_passed,
                "failed": tester.tests_run - tester.tests_passed,
                "success_rate": f"{(tester.tests_passed/tester.tests_run*100):.1f}%" if tester.tests_run > 0 else "0%"
            },
            "results": results,
            "timestamp": datetime.now().isoformat()
        }, f, indent=2)
    
    print(f"\n📄 Detailed results saved to: {results_file}")
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())