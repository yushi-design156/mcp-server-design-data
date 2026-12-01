"""MCP server 定义 — MCP protocol 标准入口点.

注册 tool（search_design_data）和 resource（设计数据索引）.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

from .config import ConfigManager
from .engine import DesignDataEngine

logger = logging.getLogger(__name__)


class SearchDesignInput(BaseModel):
    """search_design_data tool 的输入 schema."""

    category: str = Field(
        description="设计领域: architecture | product | ui | fashion | interior"
    )
    query: str = Field(
        default="",
        description="可选关键词，用于在选定类别内模糊搜索",
    )
    limit: int = Field(
        default=10,
        ge=1,
        le=50,
        description="返回结果数量 (1-50)",
    )


class ListCategoriesInput(BaseModel):
    """"list_categories tool 无输入."""

    pass


# ---------------------------------------------------------------------------
# MCP server instance
# ---------------------------------------------------------------------------

MCP = FastMCP(
    name="design-data",
    version="0.1.0",
    description=(
        "Design素材检索与自动化生成服务。"
        "为设计师提供结构化设计数据（材质/配色/参考案例URL）。"
    ),
)


# ---------------------------------------------------------------------------
# Tool 注册
# ---------------------------------------------------------------------------

@MCP.tool()
def search_design_data(
    category: str,
    query: str = "",
    limit: int = 10,
) -> str:
    """Search design dataset (materials, color palettes, reference URLs).

    Args:
        category: One of architecture | product | ui | fashion | interior
        query: Optional free-text search keyword within the category
        limit: Number of results to return (1-50)

    Returns:
        JSON string with structured design data.
    """
    try:
        config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
        cm = ConfigManager(str(config_path))
        engine = DesignDataEngine(cm)
        result = engine.search(category=category, query=query or None, limit=limit)
        return str(MCP.json_dumps(result))  # type: ignore[attr-defined]

    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("search_design_data failed for category=%s", category)
        error_resp = {
            "category": category,
            "query": query or None,
            "error": str(exc),
            "items": [],
            "color_palettes": [],
            "referenced_urls": [],
        }
        return str(MCP.json_dumps(error_resp))  # type: ignore[attr-defined]


@MCP.tool()
def list_categories() -> str:
    """List all available design categories.

    Returns:
        JSON string of category names with descriptions.
    """
    try:
        config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
        cm = ConfigManager(str(config_path))
        engine = DesignDataEngine(cm)
        cats = engine.list_categories()
        # Attach descriptions from raw config
        raw_cats = cm.categories()
        cat_info = {name: raw_cats[name].get("description", "") for name in cats}
        return str(MCP.json_dumps({"categories": cat_info}))  # type: ignore[attr-defined]

    except Exception as exc:
        logger.exception("list_categories failed")
        error_resp = {"error": str(exc), "categories": {}}
        return str(MCP.json_dumps(error_resp))  # type: ignore[attr-defined]


# ---------------------------------------------------------------------------
# Resource 注册 — design_data index
# ---------------------------------------------------------------------------

@MCP.tool()
def get_color_systems(system_name: str = "") -> str:
    """Retrieve standardized color system data (Pantone, RAL, NCS, Crayola).

    Args:
        system_name: Optional filter — 'Pantone', 'RAL', 'NCS', 'Crayola', or '' for all.

    Returns:
        JSON string with color codes, hex values, and usage notes.
    """
    try:
        config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
        cm = ConfigManager(str(config_path))
        engine = DesignDataEngine(cm)
        data = engine.get_color_systems(system_name=system_name or None)
        return str(MCP.json_dumps(data))  # type: ignore[attr-defined]

    except Exception as exc:
        logger.exception("get_color_systems failed")
        return f'{{"error": "{exc}", "systems": []}}'


@MCP.tool()
def get_design_references(domain: str = "") -> str:
    """Retrieve curated design reference sources by domain.

    Args:
        domain: Optional filter — 'architecture', 'product', 'ui_ux', 'fashion', 'interior', or '' for all.

    Returns:
        JSON string with source name, URL, and type.
    """
    try:
        config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
        cm = ConfigManager(str(config_path))
        engine = DesignDataEngine(cm)
        data = engine.get_design_references(domain=domain or None)
        return str(MCP.json_dumps(data))  # type: ignore[attr-defined]

    except Exception as exc:
        logger.exception("get_design_references failed")
        return f'{{"error": "{exc}", "sources": []}}'


@MCP.resource("design://categories")
def categories_resource() -> str:
    """Resource endpoint: all design categories. Claude can read this to understand available data."""
    try:
        config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
        cm = ConfigManager(str(config_path))
        cats = cm.categories()
        summary = {
            name: {
                "description": cat.get("description", ""),
                "materials_count": len(cat.get("materials", [])),
                "palettes_count": len(cat.get("color_palettes", [])),
            }
            for name, cat in cats.items()
        }
        return str(MCP.json_dumps({"summary": summary}))  # type: ignore[attr-defined]

    except Exception as exc:
        logger.exception("categories_resource failed")
        return f'{{"error": "{exc}"}}'


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def main() -> None:
    """CLI entry: mcp-server-design-data"""
    parser = argparse.ArgumentParser(description="Design data MCP server")
    parser.add_argument(
        "--config",
        default=None,
        help="Path to design_data.json config (default: <repo>/config/design_data.json)",
    )
    args, _ = parser.parse_known_args()

    if args.config:
        # Override config path by patching ConfigManager's default
        original_init = ConfigManager.__init__

        def patched_init(self: ConfigManager, _: str) -> None:
            self._path = Path(args.config)  # type: ignore[attr-defined]
            self._cache = None

        ConfigManager.__init__ = patched_init
        logger.info("Using custom config: %s", args.config)

    logger.info("Starting MCP server 'design-data'...")
    MCP.run()


if __name__ == "__main__":
    main()
