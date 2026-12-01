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

## 开发

```bash
# 安装测试依赖
pip install -e ".[dev]"

# 运行测试
pytest tests/ -v

# 代码格式
black src/ tests/
