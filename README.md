# SQLite 只读查询 MCP 服务器

## 项目简介

基于官方 `mcp` SDK（FastMCP）实现的最简 MCP 服务器，只暴露一个 `query` 工具：让 Agent 或任意 MCP 客户端对指定 SQLite 数据库执行**只读 SELECT 查询**，并返回对齐的文本表格结果。

## 项目结构

```
mcp_demo/
├── README.md          # 本说明文件
├── server.py          # MCP 服务器本体（stdio 传输）
├── chatmcp.yaml       # MCP 市场/客户端的描述文件（名称、作者、工具清单、安装方式）
└── requirements.txt   # 依赖清单
```

## 环境准备

```powershell
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

依赖仅 `mcp >= 1.28.1`，Python 3.12 验证通过。

## query 工具说明

| 参数 | 类型 | 说明 |
|------|------|------|
| `db_path` | str | `.db` 数据库文件的完整路径（不写死，一次部署可查任意库） |
| `sql` | str | 必须以 `SELECT` 开头，最多返回 50 行 |

返回格式为 `列名 | 列名` 对齐的文本表格，示例：

```
查询成功，共 2 行:
id | name | age
---+------+----
1  | Kane | 18
2  | Tom  | 20
```

## 安全设计（三层防护）

1. **连接级**：所有连接以 `file:...?mode=ro` 只读模式打开，即使校验被绕过，SQLite 引擎本身也会拒绝写入
2. **语句级**：只放行 `SELECT` 开头的语句，INSERT / UPDATE / DELETE 等一律返回提示并拒绝执行
3. **资源级**：单次最多返回 50 行，避免超大结果集撑爆模型上下文

## 部署指南

单独启动（stdio 模式，启动后静默等待协议消息属正常现象）：

```powershell
python server.py
```

通用 MCP 客户端配置（mcpServers JSON，Claude Desktop / Cherry Studio / Trae 等通用）：

```json
{
  "mcpServers": {
    "sqlite-query": {
      "command": "python",
      "args": ["server.py"],
      "transport": "stdio"
    }
  }
}
```

接入 MCP 客户端（以 `langchain-mcp-adapters` 的 `MultiServerMCPClient` 为例）：

```python
client = MultiServerMCPClient(
    {
        "sqlite-query": {
            "transport": "stdio",
            "command": "python",
            "args": ["C:/PycharmProjects/mcp_demo/server.py"],
        },
    }
)
tools = await client.get_tools()
```

注册到 Trae 等编辑器的 `mcp.json` 同理：`command` 填 `python`，`args` 填 `["C:/PycharmProjects/mcp_demo/server.py"]`。

## 使用示例

配置好后直接用自然语言提问，Agent 会自动调用 `query`：

- 「用 C:/PycharmProjects/test.db 查一下 user 表里有哪些人」
- 「统计 C:/PycharmProjects/test.db 的 user 表按年龄分布」

注意：本服务器没有提供查看表结构的工具，提问时最好直接告诉 Agent 表的字段（如 "user 表有 id/name/age 字段"），否则它只能盲试 SQL。

## chatmcp.yaml

市场/客户端的描述文件，记录服务器名称（`sqlit_search`）、作者与仓库地址（`1091744358-pixel/sqlit_search`）、`query` 工具的参数说明以及 stdio 安装方式，内容与 server.py 保持同步，发布或修改工具时记得一并更新。
# 标题
