"""Firmware/server status compatibility after RM Multi-GPU deployment."""
from pathlib import Path
import re
import sys
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))
import infotab_services as gateway


class NativeServiceContractTests(unittest.TestCase):
    def test_exact_firmware_rows_and_server_mapping(self):
        src = (ROOT / "src/main.cpp").read_text()
        body = re.search(r"ServiceRow aiServices\[\] = \{(.*?)\n\};", src, re.S).group(1)
        rows = dict(re.findall(r'\{"([^"]+)",\s*"([^"]+)"', body))
        self.assertEqual(len(rows), 13)
        self.assertEqual(len(re.findall(r'\{"',body)),13)
        self.assertEqual(rows["llama_radeon"], "llama.cpp Radeon")
        self.assertEqual(rows["llama_rtx"], "llama.cpp RTX")
        self.assertEqual(rows["open_webui"], "Open WebUI")
        specs = {k: (kind, unit) for k, kind, unit in gateway.SERVICE_SPECS}
        self.assertEqual(len(specs), len(gateway.SERVICE_SPECS))
        self.assertEqual(specs["llama_radeon"], ("system", "ai-llama@radeon.service"))
        self.assertEqual(specs["llama_rtx"], ("system", "ai-llama@rtx.service"))
        self.assertEqual(specs["open_webui"], ("user", "open-webui.service"))
        self.assertEqual(set(specs) - set(rows), {"ollama", "ollama_rtx", "comfyui"})
        self.assertEqual(specs["ollama"], ("system", "ollama.service"))
        self.assertEqual(specs["ollama_rtx"], ("system", "ollama-rtx-small.service"))
        self.assertEqual(specs["comfyui"], ("system", "comfyui.service"))

    def test_status_payload_preserves_legacy_and_reports_new_units(self):
        def probe(kind, unit):
            return "stopped" if unit in ("ollama.service", "ollama-rtx-small.service",
                                         "comfyui.service") else "running"
        with patch.object(gateway, "probe", side_effect=probe):
            payload = dict(row.split("=", 1) for row in
                           gateway.snapshot().decode("ascii").splitlines())
        self.assertEqual(len(payload), 16)
        for key in ("llama_radeon", "llama_rtx", "open_webui"):
            self.assertEqual(payload[key], "running")
        for key in ("ollama", "ollama_rtx", "comfyui"):
            self.assertEqual(payload[key], "stopped")

    def test_flashed_v0910_first_substring_compatibility(self):
        src = (ROOT / "src/main.cpp").read_text()
        body = re.search(r"ServiceRow aiServices\[\] = \{(.*?)\n\};", src, re.S).group(1)
        keys = re.findall(r'\{"([^"]+)",', body)
        with patch.object(gateway, "probe", return_value="running"):
            payload = gateway.snapshot().decode("ascii")
        for key in keys:
            i = payload.find(key + "=")
            self.assertGreaterEqual(i, 0, key)
            self.assertTrue(i == 0 or payload[i-1] == "\n", key)
        self.assertLess(payload.index("llama_rtx="), payload.index("ollama_rtx="))

    def test_exact_line_matching_handles_suffix_and_order(self):
        src = (ROOT / "src/main.cpp").read_text()
        self.assertIn('String body = "\\n";', src)
        self.assertIn('const String target = String("\\n") + aiServices[i].id + "=";', src)
        payload = "\nollama_rtx=stopped\nllama_rtx=running\n"
        target = "\nllama_rtx="
        i = payload.index(target)
        self.assertEqual(payload[i+len(target):].splitlines()[0], "running")

    def test_version_consistency(self):
        src = (ROOT / "src/main.cpp").read_text()
        self.assertIn('"InfoTAB v0.9.11"', src)
        self.assertIn('"Firmware InfoTAB: v0.9.11"', src)


if __name__ == "__main__":
    unittest.main()
