import os
import unittest
from unittest.mock import patch


class ResolvePathUnderBaseTests(unittest.TestCase):
    def test_empty_stays_empty(self):
        import local_agent as agent

        self.assertEqual(agent._resolve_path_under_base(""), "")
        self.assertEqual(agent._resolve_path_under_base("   "), "")

    def test_relative_joins_base_dir(self):
        import local_agent as agent

        with patch.object(agent, "_base_dir", r"D:\agent"):
            resolved = agent._resolve_path_under_base("gdt_ca_bundle.pem")
        self.assertEqual(
            os.path.normpath(resolved),
            os.path.normpath(r"D:\agent\gdt_ca_bundle.pem"),
        )

    def test_absolute_keeps_path(self):
        import local_agent as agent

        absolute = r"D:\certs\gdt_ca_bundle.pem"
        with patch.object(agent, "_base_dir", r"D:\agent"):
            resolved = agent._resolve_path_under_base(absolute)
        self.assertEqual(os.path.normpath(resolved), os.path.normpath(absolute))

    def test_strips_quotes(self):
        import local_agent as agent

        with patch.object(agent, "_base_dir", r"D:\agent"):
            resolved = agent._resolve_path_under_base('"gdt_ca_bundle.pem"')
        self.assertEqual(
            os.path.normpath(resolved),
            os.path.normpath(r"D:\agent\gdt_ca_bundle.pem"),
        )


if __name__ == "__main__":
    unittest.main()
