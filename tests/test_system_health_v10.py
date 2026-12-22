import unittest

from scripts.system_health import throttle_flags


class SystemHealthTests(unittest.TestCase):
    def test_pi_throttle_decode(self):
        self.assertEqual(throttle_flags("throttled=0x50005"), {
            "undervoltage_now": True, "frequency_capped_now": False,
            "throttled_now": True, "undervoltage_occurred": True,
            "throttled_occurred": True})
        self.assertIsNone(throttle_flags(None))
