import unittest

from safeguards import SafetyGuard


class TestSafetyGuard(unittest.TestCase):

    def test_initial_state(self):
        guard = SafetyGuard(5)

        self.assertEqual(guard.current_iteration, 0)
        self.assertEqual(guard.remaining_iterations if hasattr(
            guard, "remaining_iterations"
        ) else guard.get_status()["remaining_iterations"], 5)
        self.assertTrue(guard.can_continue())

    def test_five_iterations_allowed(self):
        guard = SafetyGuard(5)

        for _ in range(5):
            self.assertTrue(guard.start_iteration())

        self.assertEqual(guard.current_iteration, 5)

    def test_sixth_iteration_blocked(self):
        guard = SafetyGuard(5)

        for _ in range(5):
            guard.start_iteration()

        self.assertFalse(guard.start_iteration())
        self.assertTrue(guard.is_stopped)
        self.assertFalse(guard.can_continue())

    def test_manual_stop(self):
        guard = SafetyGuard(5)
        guard.stop()

        self.assertFalse(guard.can_continue())
        self.assertFalse(guard.start_iteration())

    def test_invalid_iteration_limit(self):
        with self.assertRaises(ValueError):
            SafetyGuard(0)


if __name__ == "__main__":
    unittest.main(verbosity=2)