"""工具调用前的最低权限校验。

执行器在真正调用算子之前，把工具名与参数交给权限表：
  * `query_features` 等读算子按 `select` 校验 `layer_name`；
  * 后续若接入写入算子，按 `tool_actions` 映射到 insert/update/delete；
  * 拒绝时不执行 SQL，而是抛 `PermissionDenied`，由执行器回填给模型并写审计。
"""
from __future__ import annotations

from typing import Any

from security import permissions


def guard_call(role: str, tool_name: str, params: dict[str, Any] | None = None,
               *, principal: str = "", audit: bool = True) -> list[permissions.CheckResult]:
    """校验一次工具调用；越权直接抛 PermissionDenied（调用方负责回填）。"""
    table = permissions.get_table()
    results = table.check_tool(role, tool_name, params)
    action = table.tool_action(tool_name)
    for result in results:
        if not result.allowed:
            if audit:
                table.audit(result.role, result.table, result.action, False,
                            detail=result.reason, tool=tool_name, principal=principal)
            raise permissions.PermissionDenied(
                result.reason, role=result.role, table=result.table, action=action
            )
        # 读操作量大，只审计写操作的成功调用；拒绝事件一律审计
        if audit and action != "select":
            table.audit(result.role, result.table, result.action, True,
                        detail="允许", tool=tool_name, principal=principal)
    return results


def describe(role: str) -> str:
    """一句话说明某角色能做什么（日志与提示词用）。"""
    table = permissions.get_table()
    allowed = table.allowed_tables(role, "select")
    return (
        f"用户类别 {table.role_name(role)}（{role}）："
        f"可查询 {len(allowed)} 张表" + (f"（{'、'.join(allowed)}）" if allowed else "")
    )
