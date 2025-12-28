#!/usr/bin/env python3
"""
Test Runner for PBI Creation Tool
Comprehensive test execution with coverage and reporting
"""

import os
import sys
import argparse
import subprocess
from pathlib import Path


def run_command(cmd, description, capture_output=False):
    """Run a command and handle errors"""
    print(f"\n🔄 {description}")
    print(f"Command: {' '.join(cmd)}")

    try:
        result = subprocess.run(cmd, check=True, capture_output=capture_output, text=True)
        if capture_output:
            return result.stdout
        print(f"✅ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        if capture_output:
            print(f"Error output: {e.stdout}")
            print(f"Error stderr: {e.stderr}")
        return False


def install_test_dependencies():
    """Install test dependencies"""
    print("📦 Installing test dependencies...")

    # Check if we're in a virtual environment
    if not os.environ.get('VIRTUAL_ENV'):
        print("⚠️  Warning: Not in a virtual environment. Consider activating one first.")

    cmd = [sys.executable, "-m", "pip", "install", "-r", "tests/requirements-test.txt"]
    return run_command(cmd, "Installing test dependencies")


def run_unit_tests(verbose=False, coverage=False):
    """Run unit tests"""
    cmd = [sys.executable, "-m", "pytest", "tests/unit/"]

    if verbose:
        cmd.append("-v")

    if coverage:
        cmd.extend([
            "--cov=backend",
            "--cov=frontend",
            "--cov-report=html:tests/coverage_html",
            "--cov-report=term-missing",
            "--cov-fail-under=80"
        ])

    return run_command(cmd, "Running unit tests")


def run_integration_tests(verbose=False):
    """Run integration tests"""
    cmd = [sys.executable, "-m", "pytest", "tests/integration/"]

    if verbose:
        cmd.append("-v")

    return run_command(cmd, "Running integration tests")


def run_all_tests(verbose=False, coverage=False, parallel=False):
    """Run all tests"""
    cmd = [sys.executable, "-m", "pytest", "tests/"]

    if verbose:
        cmd.append("-v")

    if coverage:
        cmd.extend([
            "--cov=backend",
            "--cov=frontend",
            "--cov-report=html:tests/coverage_html",
            "--cov-report=term-missing",
            "--cov-report=xml:tests/coverage.xml",
            "--cov-fail-under=75"
        ])

    if parallel:
        cmd.extend(["-n", "auto"])  # Requires pytest-xdist

    return run_command(cmd, "Running all tests")


def run_specific_flow_tests():
    """Run tests for specific flows from debugging analysis"""
    flows = [
        ("tests/unit/test_01_02_frontend_backend_api.py", "Frontend & Backend API Flow"),
        ("tests/unit/test_03_04_enhanced_ai_prompt_patterns.py", "AI Service & Prompt Pattern Flow"),
        ("tests/unit/test_05_06_role_based_agents.py", "Role-Based Agent Flow"),
        ("tests/unit/test_07_08_pbi_creation_response.py", "PBI Creation & Response Flow"),
        ("tests/integration/test_end_to_end_flow.py", "End-to-End Integration Flow")
    ]

    print("\n🎯 Running Flow-Specific Tests")
    print("=" * 50)

    all_passed = True
    for test_file, flow_name in flows:
        if os.path.exists(test_file):
            cmd = [sys.executable, "-m", "pytest", test_file, "-v"]
            success = run_command(cmd, f"Testing {flow_name}")
            if not success:
                all_passed = False
        else:
            print(f"⚠️  Test file not found: {test_file}")
            all_passed = False

    return all_passed


def run_test_quality_checks():
    """Run code quality checks on test code"""
    print("\n🔍 Running Test Code Quality Checks")

    # Check test code formatting with black
    black_cmd = [sys.executable, "-m", "black", "--check", "tests/"]
    black_success = run_command(black_cmd, "Checking test code formatting (Black)")

    # Check import sorting with isort
    isort_cmd = [sys.executable, "-m", "isort", "--check-only", "tests/"]
    isort_success = run_command(isort_cmd, "Checking import sorting (isort)")

    # Check test code linting with flake8
    flake8_cmd = [sys.executable, "-m", "flake8", "tests/", "--max-line-length=100"]
    flake8_success = run_command(flake8_cmd, "Linting test code (flake8)")

    return black_success and isort_success and flake8_success


def generate_test_report():
    """Generate comprehensive test report"""
    print("\n📊 Generating Test Report")

    # Run tests with HTML report
    cmd = [
        sys.executable, "-m", "pytest",
        "tests/",
        "--cov=backend",
        "--cov=frontend",
        "--cov-report=html:tests/coverage_html",
        "--html=tests/test_report.html",
        "--self-contained-html",
        "-v"
    ]

    success = run_command(cmd, "Generating comprehensive test report")

    if success:
        print("\n📋 Test Report Generated:")
        print(f"   HTML Test Report: {Path('tests/test_report.html').absolute()}")
        print(f"   Coverage Report: {Path('tests/coverage_html/index.html').absolute()}")

    return success


def validate_test_environment():
    """Validate test environment setup"""
    print("\n🔧 Validating Test Environment")

    # Check Python version
    python_version = sys.version_info
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 8):
        print(f"❌ Python version {python_version.major}.{python_version.minor} not supported. Need Python 3.8+")
        return False
    print(f"✅ Python version {python_version.major}.{python_version.minor} OK")

    # Check if we can import main modules
    try:
        import pytest
        print(f"✅ pytest {pytest.__version__} available")
    except ImportError:
        print("❌ pytest not available. Run: pip install -r tests/requirements-test.txt")
        return False

    # Check if backend modules are importable
    sys.path.insert(0, str(Path(__file__).parent))
    try:
        import backend.main
        print("✅ Backend modules importable")
    except ImportError as e:
        print(f"⚠️  Backend import warning: {e}")

    # Check test structure
    test_dirs = ["tests/unit", "tests/integration", "tests/fixtures"]
    for test_dir in test_dirs:
        if Path(test_dir).exists():
            print(f"✅ {test_dir} directory exists")
        else:
            print(f"⚠️  {test_dir} directory missing")

    return True


def main():
    """Main test runner"""
    parser = argparse.ArgumentParser(description="PBI Creation Tool Test Runner")

    parser.add_argument("--install", action="store_true",
                       help="Install test dependencies")
    parser.add_argument("--unit", action="store_true",
                       help="Run unit tests only")
    parser.add_argument("--integration", action="store_true",
                       help="Run integration tests only")
    parser.add_argument("--flows", action="store_true",
                       help="Run flow-specific tests")
    parser.add_argument("--coverage", action="store_true",
                       help="Include coverage reporting")
    parser.add_argument("--verbose", "-v", action="store_true",
                       help="Verbose output")
    parser.add_argument("--parallel", action="store_true",
                       help="Run tests in parallel")
    parser.add_argument("--quality", action="store_true",
                       help="Run code quality checks")
    parser.add_argument("--report", action="store_true",
                       help="Generate HTML test report")
    parser.add_argument("--validate", action="store_true",
                       help="Validate test environment")
    parser.add_argument("--all", action="store_true",
                       help="Run complete test suite with all options")

    args = parser.parse_args()

    # Change to the script directory
    os.chdir(Path(__file__).parent)

    print("🚀 PBI Creation Tool Test Runner")
    print("=" * 40)

    # Validate environment first
    if args.validate or args.all:
        if not validate_test_environment():
            print("❌ Environment validation failed")
            return 1

    # Install dependencies if requested
    if args.install or args.all:
        if not install_test_dependencies():
            print("❌ Failed to install test dependencies")
            return 1

    # Determine what tests to run
    success = True

    if args.unit:
        success &= run_unit_tests(verbose=args.verbose, coverage=args.coverage)
    elif args.integration:
        success &= run_integration_tests(verbose=args.verbose)
    elif args.flows:
        success &= run_specific_flow_tests()
    elif args.all:
        # Run everything
        success &= run_all_tests(verbose=True, coverage=True, parallel=args.parallel)
        success &= run_test_quality_checks()
        success &= generate_test_report()
    else:
        # Default: run all tests
        success &= run_all_tests(verbose=args.verbose, coverage=args.coverage, parallel=args.parallel)

    # Run quality checks if requested
    if args.quality and not args.all:
        success &= run_test_quality_checks()

    # Generate report if requested
    if args.report and not args.all:
        success &= generate_test_report()

    # Final summary
    print("\n" + "=" * 50)
    if success:
        print("🎉 ALL TESTS PASSED!")
        print("\n📋 Next Steps:")
        print("   • Review test coverage report")
        print("   • Check for any skipped tests")
        print("   • Consider adding more edge case tests")
        return 0
    else:
        print("❌ SOME TESTS FAILED!")
        print("\n🔧 Debugging Steps:")
        print("   • Check failed test output above")
        print("   • Review DEBUGGING_FLOW_ANALYSIS.md")
        print("   • Run specific flow tests: --flows")
        print("   • Validate environment: --validate")
        return 1


if __name__ == "__main__":
    sys.exit(main())