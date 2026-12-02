from pathlib import Path
import subprocess
import unittest


class FrenchTutorFrontendTests(unittest.TestCase):
    def test_controller_recovery_and_draft_contracts(self):
        result = subprocess.run(['node', '--test', 'tests/french_tutor_frontend.test.cjs'], cwd=Path(__file__).resolve().parents[1], capture_output=True, text=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
