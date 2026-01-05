"""
Test runner script.

Runs all tests with coverage reporting.
"""

import subprocess
import sys


def run_tests():
    """Run all tests with pytest."""
    print("=" * 60)
    print("Running Test Suite")
    print("=" * 60)
    print()
    
    # Run pytest with coverage
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "tests/",
            "-v",
            "--cov=src",
            "--cov-report=term-missing",
            "--cov-report=html",
            "--tb=short",
        ],
        cwd=".",
    )
    
    print()
    print("=" * 60)
    if result.returncode == 0:
        print("✓ All tests passed!")
        print("\nCoverage report generated in htmlcov/index.html")
    else:
        print("✗ Some tests failed")
    print("=" * 60)
    
    return result.returncode


if __name__ == "__main__":
    sys.exit(run_tests())

