#!/usr/bin/env python3
"""
Simple Test Runner for debugging test infrastructure
Runs tests incrementally to identify and fix issues
"""

import subprocess
import sys


def run_test_file(test_file, description):
    """Run a specific test file and report results"""
    print(f"\n{'='*60}")
    print(f"🔄 {description}")
    print(f"📁 File: {test_file}")
    print('='*60)

    cmd = [sys.executable, "-m", "pytest", test_file, "-v", "--tb=short"]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)

        if result.returncode == 0:
            print(f"✅ {description} - ALL TESTS PASSED")
            print(f"📊 Output summary:")
            # Extract passed count from output
            for line in result.stdout.split('\n'):
                if 'passed' in line and '=' in line:
                    print(f"   {line.strip()}")
            return True
        else:
            print(f"❌ {description} - SOME TESTS FAILED")
            print("\n📋 Error Summary:")

            # Show failed test summary
            in_failures = False
            for line in result.stdout.split('\n'):
                if 'FAILURES' in line:
                    in_failures = True
                elif 'short test summary' in line:
                    in_failures = False
                elif in_failures and line.strip() and not line.startswith('='):
                    print(f"   {line}")

            # Show final summary
            for line in result.stdout.split('\n'):
                if 'failed' in line and 'passed' in line and '=' in line:
                    print(f"   {line.strip()}")

            return False

    except subprocess.TimeoutExpired:
        print(f"⏰ {description} - TIMEOUT (exceeded 120 seconds)")
        return False
    except Exception as e:
        print(f"💥 {description} - ERROR: {e}")
        return False


def main():
    """Run tests incrementally"""
    print("🚀 Simple Test Runner for PBI Creation Tool")
    print("📝 Running tests incrementally to debug issues...")

    test_files = [
        ("tests/unit/test_basic_flow.py", "Basic Flow Structure Tests"),
    ]

    # Try to run tests that don't require complex imports
    all_passed = True

    for test_file, description in test_files:
        success = run_test_file(test_file, description)
        if not success:
            all_passed = False

    # Try running a simple coverage report on just the basic tests
    print(f"\n{'='*60}")
    print("📊 Running Basic Coverage Report")
    print('='*60)

    coverage_cmd = [
        sys.executable, "-m", "pytest",
        "tests/unit/test_basic_flow.py",
        "--cov=.",
        "--cov-report=term-missing",
        "--cov-report=html:tests/coverage_basic"
    ]

    try:
        result = subprocess.run(coverage_cmd, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print("✅ Coverage report generated successfully")
            print("📁 HTML report: tests/coverage_basic/index.html")
        else:
            print("⚠️  Coverage report had issues, but tests may have passed")
    except Exception as e:
        print(f"⚠️  Coverage generation skipped: {e}")

    print(f"\n{'='*60}")
    if all_passed:
        print("🎉 ALL TESTED FILES PASSED!")
        print("\n📋 Next Steps:")
        print("   • Basic test infrastructure is working")
        print("   • Ready to debug complex import issues")
        print("   • Can add more test files incrementally")
    else:
        print("⚠️  SOME ISSUES FOUND")
        print("\n🔧 Recommendations:")
        print("   • Fix failing tests before proceeding")
        print("   • Check import statements")
        print("   • Verify mock configurations")

    print("\n🔗 Quick Commands:")
    print("   python -m pytest tests/unit/test_basic_flow.py -v")
    print("   python -m pytest tests/ --collect-only  # See all available tests")
    print("   python -m pytest tests/ -k 'test_basic' # Run only basic tests")


if __name__ == "__main__":
    main()