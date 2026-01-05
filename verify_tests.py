"""
Quick test verification script.

Verifies that all test files exist and can be discovered by pytest.
"""

import subprocess
import sys
from pathlib import Path


def verify_test_structure():
    """Verify test file structure."""
    print("=" * 60)
    print("Test Structure Verification")
    print("=" * 60)
    print()
    
    test_files = {
        "Domain Tests": [
            "tests/unit/domain/test_category.py",
            "tests/unit/domain/test_product.py",
            "tests/unit/domain/test_sku.py",
        ],
        "Service Tests": [
            "tests/unit/application/test_category_service.py",
            "tests/unit/application/test_product_service.py",
            "tests/unit/application/test_sku_service.py",
        ],
        "Controller Tests": [
            "tests/unit/api/test_category_controller.py",
            "tests/unit/api/test_product_controller.py",
            "tests/unit/api/test_sku_controller.py",
        ],
    }
    
    all_exist = True
    for category, files in test_files.items():
        print(f"{category}:")
        for file_path in files:
            exists = Path(file_path).exists()
            status = "✓" if exists else "✗"
            print(f"  {status} {file_path}")
            if not exists:
                all_exist = False
        print()
    
    return all_exist


def discover_tests():
    """Discover tests using pytest."""
    print("=" * 60)
    print("Test Discovery")
    print("=" * 60)
    print()
    
    try:
        result = subprocess.run(
            [sys.executable, "-m", "pytest", "tests/", "--collect-only", "-q"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        
        if result.returncode == 0:
            lines = result.stdout.strip().split("\n")
            test_count = len([line for line in lines if "test_" in line and "::" in line])
            print(f"✓ Discovered {test_count} test functions")
            print()
            print("Test files found:")
            for line in lines:
                if ".py" in line and "test_" in line:
                    print(f"  {line.strip()}")
            return True
        else:
            print("✗ Test discovery failed")
            print(result.stderr)
            return False
    except Exception as e:
        print(f"✗ Error during test discovery: {e}")
        return False


def main():
    """Main verification function."""
    structure_ok = verify_test_structure()
    discovery_ok = discover_tests()
    
    print()
    print("=" * 60)
    if structure_ok and discovery_ok:
        print("✓ Test structure verification complete")
        print("\nTo run tests:")
        print("  pytest tests/ -v")
        print("  python run_tests.py")
    else:
        print("✗ Some issues found")
    print("=" * 60)
    
    return 0 if (structure_ok and discovery_ok) else 1


if __name__ == "__main__":
    sys.exit(main())

