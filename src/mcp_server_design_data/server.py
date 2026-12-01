"""MCP server definition for mcp-server-design-data v0.1 (mcp SDK v2.x).

Registers tools (search_design_data, list_categories, get_color_systems,
get_design_references) and a resource endpoint (design://categories).
"""

from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    # Fallback for older mcp 1.x installations
    from mcp.server.fastmcp import FastMCP as MCPServer  # type: ignore[assignment]

from pydantic import BaseModel, Field

from .config import ConfigManager
from .engine import DesignDataEngine

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Pydantic input schemas
# ---------------------------------------------------------------------------

class SearchDesignInput(BaseModel):
    """Arguments for search_design_data tool."""

    category: str = Field(
        description="Design domain — architecture | product | ui_ux | fashion | interior"
    )
    query: str = Field(default="", description="Optional keyword search within category")
    limit: int = Field(default=10, ge=1, le=50, description="Result cap (1-50)")


# ---------------------------------------------------------------------------
# MCP server instance  (auto-detects SDK v1 vs v2)
# ---------------------------------------------------------------------------

MCP = MCPServer(
    name="design-data",
    version="0.1.0",
    description=(
        "Design素材检索与自动化生成服务。"
        "为设计师提供结构化设计数据（材质/配色/参考案例URL）。"
    ),
)

# Helper: serialise tool responses (works for both v1 and v2 APIs)
def _to_json(obj):
    return json.dumps(obj, ensure_ascii=False)

# Detect if this MCP SDK uses @tool() as decorator or register_tool approach
_USE_DECORATOR = hasattr(MCP, "tool") and callable(getattr(MCP, "tool"))


# ---------------------------------------------------------------------------
# Tool registration
# ---------------------------------------------------------------------------

def _register():
    """Register tools — handles both MCP SDK v1 (decorator) and v2."""
    if _USE_DECORATOR:
        @MCP.tool()  # type: ignore[attr-defined]
        def search_design_data(
            category: str,
            query: str = "",
            limit: int = 10,
        ) -> str:
            return _do_search(category, query, limit)

        @MCP.tool()  # type: ignore[attr-defined]
        def list_categories() -> str:
            config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
            cm = ConfigManager(str(config_path))
            engine = DesignDataEngine(cm)
            cats = engine.list_categories()
            raw_cats = cm.categories()
            cat_info = {name: raw_cats[name].get("description", "") for name in cats}
            return _to_json({"categories": cat_info})

        @MCP.tool()  # type: ignore[attr-defined]
        def get_color_systems(system_name: str = "") -> str:
            config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
            cm = ConfigManager(str(config_path))
            engine = DesignDataEngine(cm)
            data = engine.get_color_systems(system_name=system_name or None)
            return _to_json(data)

        @MCP.tool()  # type: ignore[attr-defined]
        def get_design_references(domain: str = "") -> str:
            config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
            cm = ConfigManager(str(config_path))
            engine = DesignDataEngine(cm)
            data = engine.get_design_references(domain=domain or None)
            return _to_json(data)

        def categories_resource():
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
            return _to_json({"summary": summary})

        if hasattr(MCP, "resource"):  # type: ignore[attr-defined]
            MCP.resource("design://categories")(categories_resource)  # type: ignore[attr-defined]

    else:
        # v2 manual registration style (if needed in future)
        pass


def _do_search(category: str, query: str, limit: int) -> str:
    """Run search with error handling."""
    try:
        config_path = Path(__file__).parent.parent.parent / "config" / "design_data.json"
        cm = ConfigManager(str(config_path))
        engine = DesignDataEngine(cm)
        result = engine.search(category=category, query=query or None, limit=limit)
        return _to_json(result)
    except Exception as exc:  # pylint: disable=broad-except
        logger.exception("search_design_data failed for category=%s", category)
        return _to_json({
            "category": category,
            "query": query or None,
            "error": str(exc),
            "items": [],
            "color_palettes": [],
            "referenced_urls": [],
        })


_register()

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
        original_init = ConfigManager.__init__
        def patched_init(self, _: str) -> None:
            self._path = Path(args.config)  # type: ignore[attr-defined]
            self._cache = None
        ConfigManager.__init__ = patched_init
        logger.info("Using custom config: %s", args.config)

    logger.info("Starting MCP server 'design-data' (stdio mode)...")
    MCP.run()


if __name__ == "__main__":
    main()
