import sqlite3
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# SQLite 只读查询 MCP：连接以只读模式打开，从源头禁止写入
mcp = FastMCP("sqlite-query")


@mcp.tool()
def query(db_path: str, sql: str) -> str:
    """对指定的 SQLite 数据库执行只读 SELECT 查询并返回结果表格。
    db_path 为 .db 文件的完整路径；sql 必须以 SELECT 开头，最多返回 50 行。"""
    if not sql.lstrip().lower().startswith("select"):
        return "只允许 SELECT 查询，本服务器不支持写入操作。"
    path = Path(db_path).resolve().as_posix()
    if not Path(path).exists():
        return f"数据库文件不存在: {path}"
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        cur = con.execute(sql)
        columns = [d[0] for d in cur.description]
        rows = cur.fetchmany(50)
    finally:
        con.close()
    if not rows:
        return "查询成功，共 0 行。"
    widths = [max(len(str(c)), *(len(str(r[i])) for r in rows)) for i, c in enumerate(columns)]
    lines = [" | ".join(str(c).ljust(widths[i]) for i, c in enumerate(columns))]
    lines.append("-+-".join("-" * w for w in widths))
    lines += [" | ".join(str(r[i]).ljust(widths[i]) for i in range(len(columns))) for r in rows]
    return f"查询成功，共 {len(rows)} 行:\n" + "\n".join(lines)


if __name__ == "__main__":
    mcp.run()
