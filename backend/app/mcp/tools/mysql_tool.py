"""
MySQL Tool Wrappers for MCP
Provides async SQL query operations for MySQL database.
"""
from databases import Database
from typing import Dict, Any, List, Optional
import os
import logging

logger = logging.getLogger(__name__)

# MySQL database setup
MYSQL_URL = os.getenv(
    "MYSQL_URL",
    "mysql+aiomysql://root:rootpwd@localhost:3306/demo"
)

database: Optional[Database] = None


def get_database() -> Database:
    """Get or create MySQL database connection."""
    global database
    if database is None:
        database = Database(MYSQL_URL)
        logger.info(f"MySQL Database object created: {MYSQL_URL}")
    return database


async def mysql_query_one(
    sql: str,
    values: Optional[Dict[str, Any]] = None
) -> Optional[Dict[str, Any]]:
    """
    Execute a SQL query and return a single row.

    Args:
        sql: SQL query string (use :param for placeholders)
        values: Dictionary of parameter values

    Returns:
        Single row as dictionary, or None if no results
    """
    db = get_database()
    values = values or {}

    await db.connect()
    try:
        row = await db.fetch_one(query=sql, values=values)
        result = dict(row) if row else None
        logger.info(f"mysql_query_one executed: {sql[:100]}...")
        return result
    finally:
        await db.disconnect()


async def mysql_query_many(
    sql: str,
    values: Optional[Dict[str, Any]] = None,
    limit: Optional[int] = None
) -> List[Dict[str, Any]]:
    """
    Execute a SQL query and return multiple rows.

    Args:
        sql: SQL query string (use :param for placeholders)
        values: Dictionary of parameter values
        limit: Optional limit on number of rows to return

    Returns:
        List of rows as dictionaries
    """
    db = get_database()
    values = values or {}

    # Add LIMIT clause if specified and not already in query
    if limit and "LIMIT" not in sql.upper():
        sql = f"{sql} LIMIT {limit}"

    await db.connect()
    try:
        rows = await db.fetch_all(query=sql, values=values)
        results = [dict(row) for row in rows]
        logger.info(
            f"mysql_query_many executed: {sql[:100]}..., "
            f"returned {len(results)} rows"
        )
        return results
    finally:
        await db.disconnect()


async def mysql_execute(
    sql: str,
    values: Optional[Dict[str, Any]] = None
) -> Dict[str, Any]:
    """
    Execute a SQL statement (INSERT, UPDATE, DELETE).

    Args:
        sql: SQL statement string (use :param for placeholders)
        values: Dictionary of parameter values

    Returns:
        Dictionary with 'affected_rows' and optionally 'last_insert_id'
    """
    db = get_database()
    values = values or {}

    await db.connect()
    try:
        result = await db.execute(query=sql, values=values)
        logger.info(
            f"mysql_execute executed: {sql[:100]}..., "
            f"affected rows: {result}"
        )
        return {
            "affected_rows": result,
            "last_insert_id": result if "INSERT" in sql.upper() else None
        }
    finally:
        await db.disconnect()


async def mysql_execute_many(
    sql: str,
    values_list: List[Dict[str, Any]]
) -> Dict[str, int]:
    """
    Execute a SQL statement multiple times with different parameters.

    Args:
        sql: SQL statement string (use :param for placeholders)
        values_list: List of parameter dictionaries

    Returns:
        Dictionary with total count of affected rows
    """
    db = get_database()

    await db.connect()
    try:
        total_affected = 0
        for values in values_list:
            result = await db.execute(query=sql, values=values)
            total_affected += result

        logger.info(
            f"mysql_execute_many executed {len(values_list)} times, "
            f"total affected: {total_affected}"
        )
        return {
            "executions": len(values_list),
            "total_affected_rows": total_affected
        }
    finally:
        await db.disconnect()


# Tool schemas for MCP registration
MYSQL_TOOLS_SCHEMA = {
    "mysql.query_one": {
        "description": "Execute a SQL query and return a single row",
        "inputs": {
            "sql": {"type": "string", "required": True},
            "values": {"type": "object", "default": {}}
        },
        "outputs": {
            "row": {"type": "object", "nullable": True}
        }
    },
    "mysql.query_many": {
        "description": "Execute a SQL query and return multiple rows",
        "inputs": {
            "sql": {"type": "string", "required": True},
            "values": {"type": "object", "default": {}},
            "limit": {"type": "integer", "nullable": True}
        },
        "outputs": {
            "rows": {"type": "array"}
        }
    },
    "mysql.execute": {
        "description": "Execute a SQL statement (INSERT, UPDATE, DELETE)",
        "inputs": {
            "sql": {"type": "string", "required": True},
            "values": {"type": "object", "default": {}}
        },
        "outputs": {
            "affected_rows": {"type": "integer"},
            "last_insert_id": {"type": "integer", "nullable": True}
        }
    },
    "mysql.execute_many": {
        "description": "Execute a SQL statement multiple times with different parameters",
        "inputs": {
            "sql": {"type": "string", "required": True},
            "values_list": {"type": "array", "required": True}
        },
        "outputs": {
            "executions": {"type": "integer"},
            "total_affected_rows": {"type": "integer"}
        }
    }
}
