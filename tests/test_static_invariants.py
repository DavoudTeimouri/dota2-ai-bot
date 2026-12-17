"""Repository invariants that can run without a Dota 2 or Lua runtime."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
BOTS = ROOT / "vscripts" / "bots"


class StaticInvariants(unittest.TestCase):
    def test_top_level_botname_derefs_are_nil_guarded(self):
        checked = 0
        for path in BOTS.glob("*.lua"):
            lines = path.read_text().splitlines()
            for i, line in enumerate(lines):
                if not re.match(r"^local botName = bot:GetUnitName\(\);?$", line):
                    continue
                prefix = "\n".join(lines[:i])
                bot_assignment = prefix.rfind("local bot = GetBot()")
                self.assertGreaterEqual(bot_assignment, 0, f"{path}:{i + 1}: no bot assignment")
                self.assertIn(
                    "if bot == nil",
                    prefix[bot_assignment:],
                    f"{path}:{i + 1}: bot:GetUnitName() before nil guard",
                )
                checked += 1
        self.assertGreater(checked, 0)

    def test_static_string_find_calls_use_plain_mode(self):
        checked = 0
        pattern = re.compile(
            r"string\.find\(([^,]+),\s*(['\"])(.*?)\2\s*(?:,\s*1\s*,\s*true)?\s*\)"
        )
        for path in BOTS.rglob("*.lua"):
            for match in pattern.finditer(path.read_text()):
                if match.group(3) is None:
                    self.fail(
                        f"{path}: static string.find missing plain=true: {match.group(0)}"
                    )
                checked += 1
        self.assertGreater(checked, 0)

    def test_mode_desire_caches_are_not_commented_out(self):
        checked = 0
        for path in BOTS.glob("mode_*_generic.lua"):
            text = path.read_text()
            self.assertNotIn("-- local cacheKey", text, str(path))
            self.assertNotIn("-- J.Utils.SetCachedVars", text, str(path))
            checked += 1
        self.assertGreater(checked, 0)

    def test_chat_parser_accepts_single_token_commands(self):
        text = (BOTS / "hero_selection.lua").read_text()
        self.assertIn(r'Utils.TrimString(command):match("^(%S+)%s*(.*)$")', text)
        self.assertIn('type(ChatText) ~= "string"', text)
        self.assertIn('type(name) ~= "string" or name == ""', text)

    def test_dead_mode_files_are_removed(self):
        for name in (
            "--mode_item_generic.lua",
            "mode_retreat_generic_wip.lua",
            "mode_assemble_with_humans_generic.lua",
        ):
            self.assertFalse((BOTS / name).exists(), name)


if __name__ == "__main__":
    unittest.main()
