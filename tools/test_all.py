#!/usr/bin/env python3
"""Master test suite runner — validates everything."""

import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import subprocess
import sys

test_scripts = [
    ("Smoke Test", "test_smoke.py"),
    ("Delivery Pickup Test", "tools/test_delivery_pickup.py"),
    ("Integration Test", "tools/test_integration_full_session.py"),
    ("Unit Test Suite", "tools/test_unit_core_systems.py"),
]


def run_test(name, script):
    """Run a test script and capture result."""
    print(f"\n{'=' * 60}")
    print(f"Running: {name}")
    print("=" * 60)

    # Run from the repo root, not from tools/
    result = subprocess.run(
        [sys.executable, script],
        cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    )

    if result.returncode == 0:
        print(f"[OK] {name} PASSED")
        return True
    else:
        print(f"[FAIL] {name} FAILED (exit code: {result.returncode})")
        return False


def main():
    print("=" * 60)
    print("MASTER TEST SUITE - Full Validation")
    print("=" * 60)

    results = []
    for name, script in test_scripts:
        passed = run_test(name, script)
        results.append((name, passed))

    # Summary
    print(f"\n{'=' * 60}")
    print("SUMMARY")
    print("=" * 60)

    passed_count = sum(1 for _, p in results if p)
    total_count = len(results)

    for name, passed in results:
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} {name}")

    print(f"\nTotal: {passed_count}/{total_count} passed")

    if passed_count == total_count:
        print("\nALL TESTS PASSED - Code quality: 10/10")
        return 0
    else:
        print(f"\n{total_count - passed_count} test(s) failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
