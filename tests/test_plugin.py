import contextlib
import importlib.util
import io
import unittest
from pathlib import Path

from ruamel.yaml import YAML

ROOT = Path(__file__).resolve().parents[1]


def read_manifest():
    return YAML(typ="safe").load((ROOT / "plugin.yaml").read_text(encoding="utf-8"))


class RecordingContext:
    def __init__(self):
        self.tools = []
        self.hooks = []

    def register_tool(self, name, *args, **kwargs):
        self.tools.append(name)

    def register_hook(self, hook_name, *args, **kwargs):
        self.hooks.append(hook_name)


class PluginTests(unittest.TestCase):
    def test_registration_matches_empty_capabilities_and_is_silent(self):
        manifest = read_manifest()
        self.assertEqual(manifest["provides_tools"], [])
        self.assertEqual(manifest["provides_hooks"], [])
        self.assertEqual(manifest["requires_env"], [])
        spec = importlib.util.spec_from_file_location("hermes_taku", ROOT / "__init__.py")
        if spec is None or spec.loader is None:
            self.fail("Hermes plugin entry point could not be imported")
        plugin = importlib.util.module_from_spec(spec)
        ctx = RecordingContext()
        stdout, stderr = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            with self.assertNoLogs(level="DEBUG"):
                spec.loader.exec_module(plugin)
                self.assertIsNone(plugin.register(ctx))
        self.assertEqual(ctx.tools, manifest["provides_tools"])
        self.assertEqual(ctx.hooks, manifest["provides_hooks"])
        self.assertEqual((stdout.getvalue(), stderr.getvalue()), ("", ""))

    def test_reserved_settings_have_inert_defaults(self):
        manifest = read_manifest()
        settings = manifest["config_schema"]
        self.assertEqual(
            {key: (value["type"], value["default"]) for key, value in settings.items()},
            {
                "owner_only": ("bool", False),
                "adb_path": ("str", ""),
                "allowed_serials": ("list", []),
                "guard_mode": ("str", "warn"),
                "guard_block_scope": ("str", "allowlisted_or_unspecified"),
            },
        )
        self.assertIs(settings["owner_only"]["default"], False)
