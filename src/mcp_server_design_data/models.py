"""mcp_server_design_data — 设计素材检索与自动化生成 MCP Server.

提供结构化设计数据（材质/配色/参考案例URL），支持多领域搜索。
用法: mcp-server-design-data --config config/design_data.json
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from mcp.server.fastmcp import FastMCP
from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Logging setup — structured JSON where possible
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Data models — Pydantic for type safety
# ---------------------------------------------------------------------------

class MaterialReference(BaseModel):
    """单一材质参考条目."""
    name: str
    category: str  # e.g. "wood", "metal", "fabric"
    hex_colors: List[str] = Field(default_factory=list)
    description: str = ""
    source_url: Optional[str] = None


class DesignCategory(BaseModel):
    """一个设计领域及其数据结构."""
    name: str
    description: str
    materials: List[MaterialReference] = Field(default_factory=list)
    color_palettes: List[List[str]] = Field(default_factory=list)
    reference_urls: List[str] = Field(default_factory=list)


class DesignQuery(BaseModel):
    """用户查询的标准化输入."""
    category: str = Field(
        description="设计领域，如 'architecture', 'product', 'ui', 'fashion'"
    )
    query: Optional[str] = Field(
        None,
        description="可选的自由文本搜索关键词",
    )
    limit: int = Field(
        10, ge=1, le=50, description="返回结果数量上限"
    )


class DesignResult(BaseModel):
    """设计数据查询的标准化输出."""
    category: str
    query: Optional[str]
    total_matches: int
    items: List[Dict[str, Any]] = Field(default_factory=list)
    color_palettes: List[List[str]] = Field(default_factory=list)
    referenced_urls: List[str] = Field(default_factory=list)
