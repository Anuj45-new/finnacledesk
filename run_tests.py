#!/usr/bin/env python
"""Quick test runner to verify the implementation."""

import subprocess
import sys

# Test 1: Module 4 tests
print("=" * 70)
print("STEP 8: Running tests/test_module4.py")
print("=" * 70)
result1 = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/test_module4.py", "-v", "--tb=short"],
    cwd=".",
    capture_output=False
)

# Test 2: Full test suite
print("\n" + "=" * 70)
print("STEP 9: Running full pytest suite")
print("=" * 70)
result2 = subprocess.run(
    [sys.executable, "-m", "pytest", "-v", "--tb=short"],
    cwd=".",
    capture_output=False
)

sys.exit(max(result1.returncode, result2.returncode))
