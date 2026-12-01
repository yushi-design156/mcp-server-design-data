# mcp-server-design-data

设计素材检索与自动化生成 MCP Server。为设计师提供结构化设计数据（材质/配色/参考案例URL），支持 architecture / product / ui_ux / fashion / interior 五大领域检索。

## 快速开始

### 安装
```bash
pip install -e .
```

### 作为 MCP Server 运行
```bash
mcp-server-design-data
# 或使用 npx:
npx -y @modelcontextprotocol/server-design-data
```

### Claude Desktop 配置 (claude_desktop_config.json)
```json
{
  "mcpServers": {
    "design-data": {
      "command": "python",
      "args": ["-m", "mcp_server_design_data.server"],
      "env": {}
    }
  }
}
```

## Tools

### search_design_data( category, query="", limit=10 )
在设计领域内搜索结构化素材数据。

**参数:**
- `category`: 设计领域 — architecture | product | ui_ux | fashion | interior
- `query`: 可选自由文本关键词
- `limit`: 返回结果数 (1-50)

**返回:**
```json
{
  "category": "architecture",
  "query": null,
  "total_matches": 5,
  "items": [...],
  "color_palettes": [["#1C1C1E","#48484A"]],
  "referenced_urls": ["https://archdaily.com/"]
}
```

### list_categories()
列出所有可用的设计领域及其描述。

### get_color_systems( system_name="" )
获取标准化色号系统（Pantone / RAL / NCS / Crayola）。

## Data 结构

数据驱动 — 编辑 `config/design_data.json` 即可扩展领域，无需改代码。

每个 category 包含：
- `materials`: 材质条目 [{name, category, hex_colors, description, source_url}]
- `color_palettes`: 配色方案 (2D color hex arrays)
- `reference_urls`: 引用来源 URL

## Architecture

```
┌─────────────┐     MCP protocol      ┌──────────────────┐
│   Claude AI │ ◄──── Tool Call ────► │ mcp-server-      │
│   / Cursor  │                       │ design-data      │
│             │                       │                  │
└─────────────┘                       │  server.py       │
                                       │  ├── search_data  │
                                       │  ├── get_colors   │
                                       │  ├── list_cats    │
                                       │  └── get_refs     │
                                       │                  │
                                       │ ┌──────────┐     │
                                       │ │engine.py │     │
                                       │ │search /  │     │
                                       │ │filter    │     │
                                       │ └──────────┘     │
                                       │                  │
                                       │ ┌──────────┐     │
                                       │ │data.json │     │
                                       │ │color_systems│   │
                                       │ │design_refs│      │
                                       │ └──────────┘     │
                                       └──────────────────┘
```

## Data Structure (v3)

`config/design_data.json` covers 5 domains + color systems:
- **architectural materials**: concrete/glass/timber/steel/brick with hex palettes
- **product materials**: anodized aluminum, polycarbonate, silicone rubber
- **UI/UX styles**: glassmorphism, neumorphism, dark mode palette
- **fashion fabrics**: merino wool, denim, recycled polyester, vegan leather
- **interior flooring**: terrazzo, bamboo, cork, carpet tile
- **color systems**: Pantone (19-4052 TCX Classic Blue etc.), RAL Classic, NCS, Crayola
- **design references**: ArchDaily, Dezeen, Material Bank, Framer Community, Vogue Runway

## Test Results

```bash
cd ~/Projects/mcp-server-design-data
pytest tests/test_engine.py -v
```

**Result: 8 tests passed (0 errors), Duration 83ms** — all assertions verified.
