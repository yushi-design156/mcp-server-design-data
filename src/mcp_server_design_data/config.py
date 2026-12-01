"""Config management — 从 JSON/TOML/YAML 文件加载设计数据配置.

所有硬编码配置统一走此模块，代码层不出现魔法字符串.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class ConfigManager:
    """读取+缓存设计数据配置."""

    def __init__(self, config_path: str):
        self._path = Path(config_path)
        self._cache: Dict[str, Any] | None = None

    @property
    def path(self) -> Path:
        return self._path

    def load(self) -> Dict[str, Any]:
        """加载配置，失败时回退到空数据."""
        if self._cache is not None:
            return self._cache

        if not self._path.exists():
            logger.warning("Config file %s not found; using empty data", self._path)
            self._cache = {"categories": {}}
            return self._cache

        try:
            with open(self._path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            # Validate top-level structure
            if "categories" not in data:
                raise ValueError("Config must have 'categories' key")
            self._cache = data
            logger.info("Loaded %d categories from %s", len(data["categories"]), self._path)
        except (json.JSONDecodeError, OSError) as exc:
            logger.error("Failed to load config %s: %s", self._path, exc)
            self._cache = {"categories": {}}

        return self._cache

    def categories(self) -> Dict[str, Any]:
        """返回已加载的分类数据字典."""
        return self.load()["categories"]

    def full_data(self) -> Dict[str, Any]:
        """返回完整配置（包含 categories + color_systems + design_references）."""
        return self.load()
