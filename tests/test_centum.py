"""
Unit and Integration Tests for codeanba Centum Verification Engine
"""

import unittest
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from codeanba.agent_bridge import verify_code
from codeanba.core.types import LayerStatus

class TestCodeAnba(unittest.TestCase):
    def test_clean_code_passes(self):
        clean_code = '''
def add(a: int, b: int) -> int:
    """Adds two integers."""
    return a + b
'''
        res = verify_code(clean_code)
        self.assertTrue(res.success)
        self.assertEqual(res.status, "CERTIFIED_FLAWLESS")
        self.assertGreaterEqual(res.passed_layers_count, 98)

    def test_self_healing_division_by_zero(self):
        buggy_code = '''
def calculate_average(total: float, count: int) -> float:
    """Returns average."""
    return total / count
'''
        res = verify_code(buggy_code)
        self.assertTrue(res.success)
        self.assertIn("count == 0", res.verified_code)

if __name__ == "__main__":
    unittest.main()
