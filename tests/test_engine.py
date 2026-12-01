# Design data MCP server测试套件.
import pytest
from unittest.mock import patch, MagicMock

from mcp_server_design_data.config import ConfigManager
from mcp_server_design_data.engine import DesignDataEngine


# Test config file path — create temp fixture directory is handled by conftest.py
TEST_CONFIG = """
{
  "categories": {
    "architecture": {
      "name": "Architecture",
      "description": "Arch building",
      "materials": [
        {"name": "Concrete", "category": "concrete", "hex_colors": ["#8C8C8C"], "description": "Raw concrete"}
      ],
      "color_palettes": [["#123456"]],
      "reference_urls": ["https://arch.local/"]
    }
  }
}
"""


@pytest.fixture
def config_file(tmp_path, monkeypatch):
    """Write test config to tmp dir."""
    path = tmp_path / "test_config.json"
    path.write_text(TEST_CONFIG)
    return str(path)


class TestConfigManager:
    def test_load_valid_config(self, config_file):
        cm = ConfigManager(config_file)
        data = cm.load()
        assert "categories" in data
        assert "architecture" in data["categories"]

    def test_cache_after_first_load(self, config_file):
        cm = ConfigManager(config_file)
        first = cm.load()
        second = cm.load()
        assert first is second  # Same object (cached)

    def test_missing_file_returns_empty(self):
        cm = ConfigManager("/non/existent/path.json")
        data = cm.load()
        assert data == {"categories": {}}


class TestDesignDataEngine:
    def test_search_by_category(self, config_file):
        cm = ConfigManager(config_file)
        engine = DesignDataEngine(cm)
        result = engine.search("architecture")
        assert result["category"] == "architecture"
        assert len(result["items"]) == 1
        assert result["total_matches"] == 1
        assert result["items"][0]["name"] == "Concrete"

    def test_search_with_query(self, config_file):
        cm = ConfigManager(config_file)
        engine = DesignDataEngine(cm)
        result = engine.search("architecture", query="con")
        assert len(result["items"]) == 1  # Concrete matches

    def test_search_unknown_category_returns_fallback(self, config_file):
        cm = ConfigManager(config_file)
        engine = DesignDataEngine(cm)
        result = engine.search("nonexistent")
        assert result["category"] == "__all__"
        assert len(result["items"]) >= 1

    def test_list_categories(self, config_file):
        cm = ConfigManager(config_file)
        engine = DesignDataEngine(cm)
        cats = engine.list_categories()
        assert "architecture" in cats

    def test_limit_truncation(self, config_file):
        # Add more materials to test data and verify limit works
        import tempfile, json as _json
        with open(config_file, 'r') as f:
            cfg = _json.load(f)

        for i in range(15):
            cfg["categories"]["architecture"]["materials"].append({
                "name": f"Mat{i}", "category": "x",
                "hex_colors": [], "description": f"d{i}"
            })

        with tempfile.NamedTemporaryFile(suffix='.json', delete=False, mode='w') as tmp_f:
            _json.dump(cfg, tmp_f)
            cfg_path = tmp_f.name

        extra_cm = ConfigManager(cfg_path)
        extra_engine = DesignDataEngine(extra_cm)
        result = extra_engine.search("architecture", limit=5)
        assert len(result["items"]) <= 5  # truncated
