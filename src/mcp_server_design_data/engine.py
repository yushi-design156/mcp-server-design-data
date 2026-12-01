"""Design data engine — 核心检索逻辑，纯函数，无副作用.

给定类别+查询，返回结构化设计数据.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from .config import ConfigManager

logger = logging.getLogger(__name__)


class DesignDataEngine:
    """无状态检索引擎 — 所有计算是纯函数."""

    def __init__(self, config_manager: ConfigManager):
        self._cm = config_manager

    def search(
        self,
        category: str,
        query: Optional[str] = None,
        limit: int = 10,
    ) -> Dict[str, Any]:
        """主检索入口.

        Args:
            category: 设计领域 (architecture/product/UI/fashion/interior)
            query: 可选的自由文本关键词搜索（模糊匹配）
            limit: 返回条目上限

        Returns:
            DesignResult 序列化的字典
        """
        cats = self._cm.categories()
        cat_data = cats.get(category)

        if cat_data is None:
            logger.warning("Unknown category: %s; available: %s", category, list(cats.keys()))
            # Return fallback: all categories' first N items
            return self._search_all(query, limit)

        materials = cat_data.get("materials", [])
        palettes = cat_data.get("color_palettes", [])
        urls = cat_data.get("reference_urls", [])

        # Filter by query if provided
        filtered: List[Dict[str, Any]] = []
        if query and query.strip():
            q_lower = query.lower()
            for m in materials:
                name = m.get("name", "").lower()
                desc = m.get("description", "").lower()
                if q_lower in name or q_lower in desc:
                    filtered.append(dict(m))
        else:
            # Return all as dicts
            filtered = [dict(m) for m in materials]

        # Truncate to limit
        total = len(filtered)
        filtered = filtered[:limit]

        return {
            "category": category,
            "query": query,
            "total_matches": total,
            "items": filtered,
            "color_palettes": palettes,
            "referenced_urls": urls,
        }

    def _search_all(
        self,
        query: Optional[str] = None,
        limit: int = 10,
    ) -> Dict[str, Any]:
        """跨所有类别搜索."""
        cats = self._cm.categories()
        all_items: List[Dict[str, All]] = []
        all_palettes: list[list[str]] = []
        all_urls: list[str] = []

        for cat_name, cat_data in cats.items():
            materials = cat_data.get("materials", [])
            palettes = cat_data.get("color_palettes", [])
            urls = cat_data.get("reference_urls", [])

            for m in materials:
                entry = dict(m)
                entry["_category"] = cat_name  # meta field
                all_items.append(entry)

            all_palettes.extend(palettes)
            all_urls.extend(urls)

        # Filter/query
        if query and query.strip():
            q_lower = query.lower()
            all_items = [
                it for it in all_items
                if q_lower in it.get("name", "").lower()
                or q_lower in it.get("description", "").lower()
            ]

        total = len(all_items)
        all_items = all_items[:limit]

        return {
            "category": "__all__",
            "query": query,
            "total_matches": total,
            "items": all_items,
            "color_palettes": all_palettes,
            "referenced_urls": all_urls,
        }

    def list_categories(self) -> List[str]:
        """返回所有可用设计领域列表."""
        return sorted(self._cm.categories().keys())

    def get_color_systems(self, system_name: Optional[str] = None) -> Dict[str, Any]:
        """Retrieve color system data (Pantone, RAL, NCS, Crayola)."""
        raw = self._cm.config_data()
        systems = raw.get("color_systems", {})
        
        if not systems:
            return {"systems": [], "note": "No color_systems in config"}

        all_systems = systems.get("systems", [])
        desc = systems.get("description", "")
        name = systems.get("name", "Color Systems")

        if system_name and system_name.strip():
            all_systems = [s for s in all_systems if s["system"].lower() == system_name.lower()]

        return {
            "name": name,
            "description": desc,
            "systems_count": len(all_systems),
            "systems": all_systems,
        }

    def get_design_references(self, domain: Optional[str] = None) -> Dict[str, Any]:
        """Retrieve curated design reference sources by domain."""
        raw = self._cm.config_data()
        refs = raw.get("design_references", {})
        
        if not refs:
            return {"sources": [], "note": "No design_references in config"}

        all_sources = refs.get("sources", [])
        desc = refs.get("description", "")
        name = refs.get("name", "Design References")

        if domain and domain.strip():
            all_sources = [s for s in all_sources if s.get("domain", "").lower() == domain.lower()]

        return {
            "name": name,
            "description": desc,
            "sources_count": len(all_sources),
            "sources": all_sources,
        }
