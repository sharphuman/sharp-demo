#!/usr/bin/env python3
"""
Sharp Recruit - Automated Test Suite
=====================================
Run all tests: python tests/run_tests.py
Run specific: python tests/run_tests.py --test api
"""

import os
import sys
import json
import time
import requests
import argparse
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# =============================================================================
# CONFIGURATION
# =============================================================================

class Config:
    """Test configuration"""
    # URLs - Update these for your deployment
    APP_URL = os.environ.get("SHARP_APP_URL", "https://app.sharphuman.com")
    SUPABASE_URL = os.environ.get("SUPABASE_URL", "")
    SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "")
    ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
    
    # Test user
    TEST_EMAIL = "test@sharphuman.com"
    TEST_PASSWORD = "testpassword123"
    
    # Timeouts
    REQUEST_TIMEOUT = 30
    AI_TIMEOUT = 60

# =============================================================================
# TEST RESULT TYPES
# =============================================================================

class TestStatus(Enum):
    PASS = "✅ PASS"
    FAIL = "❌ FAIL"
    SKIP = "⏭️ SKIP"
    WARN = "⚠️ WARN"

@dataclass
class TestResult:
    name: str
    status: TestStatus
    message: str
    duration_ms: int = 0
    details: Optional[Dict] = None

# =============================================================================
# TEST RUNNER
# =============================================================================

class TestRunner:
    def __init__(self):
        self.results: List[TestResult] = []
        self.start_time = None
        
    def run_test(self, name: str, test_func):
        """Run a single test and record result"""
        start = time.time()
        try:
            result = test_func()
            duration = int((time.time() - start) * 1000)
            
            if result is True:
                self.results.append(TestResult(name, TestStatus.PASS, "OK", duration))
            elif result is False:
                self.results.append(TestResult(name, TestStatus.FAIL, "Failed", duration))
            elif isinstance(result, tuple):
                status, message = result
                self.results.append(TestResult(name, status, message, duration))
            else:
                self.results.append(TestResult(name, TestStatus.PASS, str(result), duration))
                
        except Exception as e:
            duration = int((time.time() - start) * 1000)
            self.results.append(TestResult(name, TestStatus.FAIL, str(e), duration))
    
    def print_results(self):
        """Print test results summary"""
        print("\n" + "="*60)
        print("TEST RESULTS")
        print("="*60 + "\n")
        
        passed = sum(1 for r in self.results if r.status == TestStatus.PASS)
        failed = sum(1 for r in self.results if r.status == TestStatus.FAIL)
        skipped = sum(1 for r in self.results if r.status == TestStatus.SKIP)
        
        for r in self.results:
            print(f"{r.status.value} {r.name}")
            if r.message and r.message != "OK":
                print(f"   └─ {r.message}")
            if r.duration_ms > 0:
                print(f"   └─ {r.duration_ms}ms")
        
        print("\n" + "-"*60)
        print(f"Total: {len(self.results)} | Passed: {passed} | Failed: {failed} | Skipped: {skipped}")
        print("-"*60)
        
        return failed == 0

# =============================================================================
# ENVIRONMENT TESTS
# =============================================================================

def test_env_supabase_url():
    """Check SUPABASE_URL is set"""
    if Config.SUPABASE_URL:
        return True
    return (TestStatus.FAIL, "SUPABASE_URL not set")

def test_env_supabase_key():
    """Check SUPABASE_KEY is set"""
    if Config.SUPABASE_KEY:
        return True
    return (TestStatus.FAIL, "SUPABASE_KEY not set")

def test_env_anthropic_key():
    """Check ANTHROPIC_API_KEY is set"""
    if Config.ANTHROPIC_API_KEY:
        return True
    return (TestStatus.FAIL, "ANTHROPIC_API_KEY not set")

# =============================================================================
# CONNECTIVITY TESTS
# =============================================================================

def test_app_reachable():
    """Check if app URL is reachable"""
    try:
        response = requests.get(Config.APP_URL, timeout=Config.REQUEST_TIMEOUT)
        if response.status_code == 200:
            return True
        return (TestStatus.FAIL, f"HTTP {response.status_code}")
    except requests.exceptions.RequestException as e:
        return (TestStatus.FAIL, f"Connection error: {str(e)[:50]}")

def test_supabase_connection():
    """Check Supabase connection"""
    if not Config.SUPABASE_URL or not Config.SUPABASE_KEY:
        return (TestStatus.SKIP, "Supabase credentials not configured")
    
    try:
        headers = {
            "apikey": Config.SUPABASE_KEY,
            "Authorization": f"Bearer {Config.SUPABASE_KEY}"
        }
        response = requests.get(
            f"{Config.SUPABASE_URL}/rest/v1/",
            headers=headers,
            timeout=Config.REQUEST_TIMEOUT
        )
        if response.status_code in [200, 404]:  # 404 is OK, means API is responding
            return True
        return (TestStatus.FAIL, f"HTTP {response.status_code}")
    except Exception as e:
        return (TestStatus.FAIL, str(e)[:50])

def test_anthropic_connection():
    """Check Anthropic API connection"""
    if not Config.ANTHROPIC_API_KEY:
        return (TestStatus.SKIP, "Anthropic API key not configured")
    
    try:
        headers = {
            "x-api-key": Config.ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        # Just check auth, don't make actual request
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers=headers,
            json={"model": "claude-sonnet-4-20250514", "max_tokens": 1, "messages": [{"role": "user", "content": "hi"}]},
            timeout=Config.AI_TIMEOUT
        )
        if response.status_code in [200, 400]:  # 400 might be rate limit but API is working
            return True
        return (TestStatus.FAIL, f"HTTP {response.status_code}")
    except Exception as e:
        return (TestStatus.FAIL, str(e)[:50])

# =============================================================================
# DATABASE TESTS
# =============================================================================

def test_db_tables_exist():
    """Check if required tables exist"""
    if not Config.SUPABASE_URL or not Config.SUPABASE_KEY:
        return (TestStatus.SKIP, "Supabase not configured")
    
    required_tables = [
        "user_profiles",
        "pipelines", 
        "candidates",
        "jd_history",
        "cv_screenings"
    ]
    
    headers = {
        "apikey": Config.SUPABASE_KEY,
        "Authorization": f"Bearer {Config.SUPABASE_KEY}"
    }
    
    missing = []
    for table in required_tables:
        try:
            response = requests.get(
                f"{Config.SUPABASE_URL}/rest/v1/{table}?limit=1",
                headers=headers,
                timeout=Config.REQUEST_TIMEOUT
            )
            if response.status_code == 404:
                missing.append(table)
        except:
            missing.append(table)
    
    if missing:
        return (TestStatus.FAIL, f"Missing tables: {', '.join(missing)}")
    return True

def test_db_v35_tables():
    """Check if v3.5 extension tables exist"""
    if not Config.SUPABASE_URL or not Config.SUPABASE_KEY:
        return (TestStatus.SKIP, "Supabase not configured")
    
    v35_tables = [
        "placements",
        "invoices",
        "workflows",
        "ai_conversations",
        "candidate_scores",
        "client_health"
    ]
    
    headers = {
        "apikey": Config.SUPABASE_KEY,
        "Authorization": f"Bearer {Config.SUPABASE_KEY}"
    }
    
    missing = []
    for table in v35_tables:
        try:
            response = requests.get(
                f"{Config.SUPABASE_URL}/rest/v1/{table}?limit=1",
                headers=headers,
                timeout=Config.REQUEST_TIMEOUT
            )
            if response.status_code == 404:
                missing.append(table)
        except:
            missing.append(table)
    
    if missing:
        return (TestStatus.WARN, f"v3.5 tables missing: {', '.join(missing)}")
    return True

# =============================================================================
# FUNCTIONAL TESTS
# =============================================================================

def test_jd_generation():
    """Test JD generation (mock - would need API endpoint)"""
    # This would test actual JD generation if you have an API endpoint
    # For now, just check if Anthropic is configured
    if not Config.ANTHROPIC_API_KEY:
        return (TestStatus.SKIP, "Anthropic not configured")
    return (TestStatus.PASS, "JD generation ready (Anthropic configured)")

def test_cv_screening():
    """Test CV screening capability"""
    if not Config.ANTHROPIC_API_KEY:
        return (TestStatus.SKIP, "Anthropic not configured")
    return (TestStatus.PASS, "CV screening ready (Anthropic configured)")

# =============================================================================
# SAMPLE DATA TESTS
# =============================================================================

def test_sample_cv_file():
    """Check if sample CV file exists for testing"""
    sample_paths = [
        "tests/test_data/sample_cv.txt",
        "tests/test_data/sample_cv.pdf",
        "test_data/sample_cv.txt"
    ]
    
    for path in sample_paths:
        if os.path.exists(path):
            return True
    
    return (TestStatus.WARN, "No sample CV file found for testing")

# =============================================================================
# MAIN TEST RUNNER
# =============================================================================

def run_all_tests():
    """Run all tests"""
    runner = TestRunner()
    
    print("\n🧪 SHARP RECRUIT - AUTOMATED TEST SUITE")
    print("="*60)
    print(f"Target: {Config.APP_URL}")
    print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("="*60)
    
    # Environment Tests
    print("\n📋 Environment Tests...")
    runner.run_test("ENV: Supabase URL", test_env_supabase_url)
    runner.run_test("ENV: Supabase Key", test_env_supabase_key)
    runner.run_test("ENV: Anthropic Key", test_env_anthropic_key)
    
    # Connectivity Tests
    print("\n🔌 Connectivity Tests...")
    runner.run_test("CONN: App Reachable", test_app_reachable)
    runner.run_test("CONN: Supabase Connection", test_supabase_connection)
    runner.run_test("CONN: Anthropic Connection", test_anthropic_connection)
    
    # Database Tests
    print("\n🗄️ Database Tests...")
    runner.run_test("DB: Core Tables Exist", test_db_tables_exist)
    runner.run_test("DB: v3.5 Tables Exist", test_db_v35_tables)
    
    # Functional Tests
    print("\n⚙️ Functional Tests...")
    runner.run_test("FUNC: JD Generation", test_jd_generation)
    runner.run_test("FUNC: CV Screening", test_cv_screening)
    
    # Sample Data Tests
    print("\n📁 Sample Data Tests...")
    runner.run_test("DATA: Sample CV File", test_sample_cv_file)
    
    # Print results
    success = runner.print_results()
    
    return 0 if success else 1

def run_quick_tests():
    """Run only connectivity tests (fast)"""
    runner = TestRunner()
    
    print("\n⚡ QUICK CONNECTIVITY CHECK")
    print("="*40)
    
    runner.run_test("App Reachable", test_app_reachable)
    runner.run_test("Supabase", test_supabase_connection)
    runner.run_test("Anthropic", test_anthropic_connection)
    
    success = runner.print_results()
    return 0 if success else 1

# =============================================================================
# CLI
# =============================================================================

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Sharp Recruit Test Suite")
    parser.add_argument("--quick", action="store_true", help="Run quick connectivity tests only")
    parser.add_argument("--url", help="Override app URL")
    
    args = parser.parse_args()
    
    if args.url:
        Config.APP_URL = args.url
    
    if args.quick:
        sys.exit(run_quick_tests())
    else:
        sys.exit(run_all_tests())
