"""用户权限表：按用户类别（角色）控制对具体数据表的增删改查。

单一事实来源是 `config/user_permissions.yaml`；本模块只负责校验与审计，
不关心调用方是流水线、工具执行器还是 Web 服务。

三道防线
--------
1. **表结构注入**：阶段① 只把当前角色有 `select` 权限的表注入提示词，
   模型看不到无权访问的表，减少越权诱导；
2. **工具执行**：执行器在调用算子前按 `layer_name`/`table_name` 校验，
   写操作按 `insert/update/delete` 校验，拒绝时把原因回填给模型并写审计；
3. **Web 演示**：任务台选择“用户类别”，演示引擎同样过滤表并拦截越权步骤。

未在权限表中列出的表按 **fail-closed** 处理：任何角色都无权访问。
"""
from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterable

CONFIG_PATH = Path(__file__).resolve().parent.parent / "config" / "user_permissions.yaml"
PROJECT_ROOT = Path(__file__).resolve().parent.parent

ACTIONS: tuple[str, ...] = ("select", "insert", "update", "delete")
ACTION_LABELS = {"select": "查询", "insert": "新增", "update": "修改", "delete": "删除"}

# 只在 YAML 不可用时使用的兜底配置：角色存在，但没有任何表权限（fail-closed）
DEFAULT_CONFIG: dict[str, Any] = {
    "version": 0,
    "enforce": True,
    "default_role": "viewer",
    "audit_path": "data/permission_audit.jsonl",
    "actions": {a: {"name": ACTION_LABELS[a]} for a in ACTIONS},
    "roles": {
        "admin": {"name": "系统管理员", "rank": 100},
        "analyst": {"name": "业务分析员", "rank": 70},
        "operator": {"name": "运维操作员", "rank": 50},
        "viewer": {"name": "访客（只读）", "rank": 10},
    },
    "principals": {},
    "tables": {},
    "tool_actions": {},
    "audit": {"enabled": True, "max_entries": 500, "keep_denied_always": True},
}


class PermissionDenied(PermissionError):
    """越权访问：调用方应捕获并回填给模型/用户，而不是让进程崩溃。"""

    def __init__(self, message: str, *, role: str = "", table: str = "", action: str = ""):
        super().__init__(message)
        self.role = role
        self.table = table
        self.action = action


@dataclass(frozen=True)
class CheckResult:
    allowed: bool
    role: str
    table: str
    action: str
    reason: str = ""
    role_name: str = ""

    def to_dict(self) -> dict[str, Any]:
        return {
            "allowed": self.allowed,
            "role": self.role,
            "role_name": self.role_name,
            "table": self.table,
            "action": self.action,
            "reason": self.reason,
        }


@dataclass
class PermissionTable:
    """权限表的内存视图；构造时深拷贝配置，避免外部修改污染。"""

    config: dict[str, Any] = field(default_factory=lambda: json.loads(json.dumps(DEFAULT_CONFIG)))
    path: Path | None = None
    _audit_lock: threading.Lock = field(default_factory=threading.Lock, repr=False)

    # ------------------------------------------------------------------ 加载
    @classmethod
    def load(cls, path: str | Path | None = None) -> "PermissionTable":
        target = Path(path) if path else CONFIG_PATH
        config: dict[str, Any] = {}
        try:
            import yaml

            config = yaml.safe_load(target.read_text(encoding="utf-8")) or {}
        except Exception:
            config = {}
        if not isinstance(config, dict) or not config.get("roles"):
            config = json.loads(json.dumps(DEFAULT_CONFIG))
            return cls(config=config, path=target)
        merged = json.loads(json.dumps(DEFAULT_CONFIG))
        merged.update(config)
        for key in ("actions", "roles", "principals", "tables", "tool_actions", "audit"):
            if isinstance(config.get(key), dict):
                base = merged.get(key) or {}
                base.update(config[key])
                merged[key] = base
        return cls(config=merged, path=target)

    def reload(self) -> "PermissionTable":
        fresh = PermissionTable.load(self.path)
        self.config = fresh.config
        self.path = fresh.path
        return self

    # ------------------------------------------------------------------ 基本属性
    @property
    def enforce(self) -> bool:
        return bool(self.config.get("enforce", True))

    @property
    def default_role(self) -> str:
        role = str(self.config.get("default_role") or "viewer")
        return role if role in self.roles else "viewer"

    @property
    def roles(self) -> dict[str, dict[str, Any]]:
        return dict(self.config.get("roles") or {})

    @property
    def tables(self) -> dict[str, dict[str, Any]]:
        return dict(self.config.get("tables") or {})

    @property
    def principals(self) -> dict[str, str]:
        return {str(k): str(v) for k, v in (self.config.get("principals") or {}).items()}

    def role_name(self, role: str) -> str:
        return str((self.roles.get(role) or {}).get("name") or role)

    def table_name(self, table: str) -> str:
        return str((self.tables.get(table) or {}).get("name") or table)

    def resolve_role(self, principal: str | None) -> str:
        """把用户 id / 角色名解析成角色；未知值回退到 default_role。"""
        value = str(principal or "").strip()
        if not value:
            return self.default_role
        if value in self.roles:
            return value
        mapped = self.principals.get(value)
        if mapped and mapped in self.roles:
            return mapped
        return self.default_role

    # ------------------------------------------------------------------ 权限查询
    def _grants(self, role: str) -> dict[str, list[str]]:
        out: dict[str, list[str]] = {}
        for table, meta in self.tables.items():
            per_table = (meta.get("roles") or {}).get(role) or []
            out[table] = [str(a) for a in per_table if str(a) in ACTIONS]
        return out

    def allowed(self, role: str, table: str, action: str = "select") -> bool:
        return self.check(role, table, action).allowed

    def check(self, role: str, table: str, action: str = "select") -> CheckResult:
        role = self.resolve_role(role)
        action = str(action or "select").lower()
        table = str(table or "").strip()
        if not self.enforce:
            return CheckResult(True, role, table, action, "权限校验已关闭（enforce=false）", self.role_name(role))
        if action not in ACTIONS:
            return CheckResult(False, role, table, action, f"未知操作: {action}", self.role_name(role))
        if not table:
            return CheckResult(False, role, table, action, "未指定数据表", self.role_name(role))
        if table not in self.tables:
            return CheckResult(False, role, table, action,
                               f"表 {table} 未在权限表中登记，按拒绝处理", self.role_name(role))
        grants = (self.tables[table].get("roles") or {}).get(role)
        if grants is None:
            return CheckResult(False, role, table, action,
                               f"角色 {self.role_name(role)} 未被授予表 {table} 的任何权限", self.role_name(role))
        if action not in grants:
            return CheckResult(False, role, table, action,
                               f"角色 {self.role_name(role)} 没有表 {table} 的「{ACTION_LABELS.get(action, action)}」权限",
                               self.role_name(role))
        return CheckResult(True, role, table, action, "允许", self.role_name(role))

    def require(self, role: str, table: str, action: str = "select") -> CheckResult:
        result = self.check(role, table, action)
        if not result.allowed:
            raise PermissionDenied(result.reason, role=result.role, table=table, action=action)
        return result

    def allowed_actions(self, role: str, table: str) -> list[str]:
        role = self.resolve_role(role)
        grants = (self.tables.get(table) or {}).get("roles") or {}
        return [a for a in ACTIONS if a in (grants.get(role) or [])]

    def allowed_tables(self, role: str, action: str = "select",
                       tables: Iterable[str] | None = None) -> list[str]:
        role = self.resolve_role(role)
        candidates = list(tables) if tables is not None else list(self.tables)
        return [t for t in candidates if self.allowed(role, t, action)]

    def filter_tables(self, role: str, tables: Iterable[str], action: str = "select") -> list[str]:
        return self.allowed_tables(role, action, tables)

    # ------------------------------------------------------------------ 工具
    def tool_action(self, tool_name: str) -> str:
        action = str((self.config.get("tool_actions") or {}).get(tool_name) or "select").lower()
        return action if action in ACTIONS else "select"

    @staticmethod
    def tables_of_call(tool_name: str, params: dict[str, Any] | None) -> list[str]:
        """从工具参数里抽取被操作的数据表（当前工具集用 layer_name 指向表）。"""
        params = params or {}
        found: list[str] = []
        for key in ("layer_name", "table_name", "layer", "table"):
            value = params.get(key)
            if isinstance(value, str) and value.strip():
                found.append(value.strip())
            elif isinstance(value, (list, tuple)):
                found.extend(str(v).strip() for v in value if str(v).strip())
        return list(dict.fromkeys(found))

    def check_tool(self, role: str, tool_name: str, params: dict[str, Any] | None = None) -> list[CheckResult]:
        """校验一次工具调用；返回每个被涉及表的结论（可能为空=无需表权限）。"""
        action = self.tool_action(tool_name)
        return [self.check(role, table, action) for table in self.tables_of_call(tool_name, params)]

    # ------------------------------------------------------------------ 审计
    def _audit_file(self) -> Path:
        raw = str((self.config.get("audit") or {}).get("path")
                  or self.config.get("audit_path") or "data/permission_audit.jsonl")
        path = Path(raw)
        return path if path.is_absolute() else PROJECT_ROOT / path

    def audit(self, role: str, table: str, action: str, allowed: bool,
              *, detail: str = "", tool: str = "", principal: str = "") -> None:
        audit_cfg = self.config.get("audit") or {}
        if not bool(audit_cfg.get("enabled", True)):
            return
        entry = {
            "ts": time.strftime("%Y-%m-%d %H:%M:%S"),
            "role": self.resolve_role(role),
            "role_name": self.role_name(self.resolve_role(role)),
            "principal": principal,
            "table": table,
            "action": action,
            "allowed": bool(allowed),
            "tool": tool,
            "detail": detail,
        }
        path = self._audit_file()
        with self._audit_lock:
            try:
                path.parent.mkdir(parents=True, exist_ok=True)
                with path.open("a", encoding="utf-8") as fp:
                    fp.write(json.dumps(entry, ensure_ascii=False) + "\n")
                self._trim_audit(path, audit_cfg)
            except OSError:
                return

    def _trim_audit(self, path: Path, audit_cfg: dict[str, Any]) -> None:
        max_entries = int(audit_cfg.get("max_entries") or 0)
        if max_entries <= 0 or not path.exists():
            return
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            return
        if len(lines) <= max_entries:
            return
        keep_denied = bool(audit_cfg.get("keep_denied_always", True))
        denied = [line for line in lines if '"allowed": false' in line] if keep_denied else []
        others = [line for line in lines if line not in set(denied)]
        budget = max(0, max_entries - len(denied))
        kept = denied + others[-budget:] if budget else denied
        try:
            path.write_text("\n".join(kept) + "\n", encoding="utf-8")
        except OSError:
            return

    def read_audit(self, limit: int = 50) -> list[dict[str, Any]]:
        path = self._audit_file()
        if not path.exists():
            return []
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            return []
        out: list[dict[str, Any]] = []
        for line in lines[-max(0, limit):]:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return out

    # ------------------------------------------------------------------ 展示
    def matrix(self) -> list[dict[str, Any]]:
        """权限矩阵：每行一张表，列出各角色允许的操作。"""
        rows: list[dict[str, Any]] = []
        for table, meta in self.tables.items():
            row: dict[str, Any] = {
                "table": table,
                "name": str(meta.get("name") or table),
                "domain": str(meta.get("domain") or ""),
                "sensitivity": str(meta.get("sensitivity") or "normal"),
                "roles": {},
            }
            for role in self.roles:
                row["roles"][role] = self.allowed_actions(role, table)
            rows.append(row)
        return rows

    def render_matrix(self) -> str:
        role_keys = list(self.roles)
        header = "| 数据表 | 业务含义 | " + " | ".join(
            self.role_name(r) for r in role_keys
        ) + " |"
        sep = "| --- | --- | " + " | ".join("---" for _ in role_keys) + " |"
        lines = [header, sep]
        for row in self.matrix():
            cells = []
            for role in role_keys:
                actions = row["roles"].get(role) or []
                cells.append("、".join(ACTION_LABELS[a] for a in actions) or "—")
            lines.append(f"| `{row['table']}` | {row['name']} | " + " | ".join(cells) + " |")
        return "\n".join(lines)

    def summary(self) -> dict[str, Any]:
        return {
            "enforce": self.enforce,
            "default_role": self.default_role,
            "actions": [{"key": a, "name": ACTION_LABELS[a]} for a in ACTIONS],
            "roles": [
                {
                    "key": key,
                    "name": self.role_name(key),
                    "description": str((meta or {}).get("description") or ""),
                    "rank": int((meta or {}).get("rank") or 0),
                    "tables": {
                        t: self.allowed_actions(key, t) for t in self.tables
                    },
                }
                for key, meta in sorted(self.roles.items(), key=lambda kv: -int((kv[1] or {}).get("rank") or 0))
            ],
            "principals": self.principals,
            "matrix": self.matrix(),
            "path": str(self.path.relative_to(PROJECT_ROOT)).replace("\\", "/") if self.path and PROJECT_ROOT in self.path.parents else str(self.path or ""),
            "audit": self.read_audit(limit=20),
        }


_TABLE: PermissionTable | None = None
_TABLE_LOCK = threading.Lock()


def get_table() -> PermissionTable:
    """进程级单例（读取 config/user_permissions.yaml）。"""
    global _TABLE
    with _TABLE_LOCK:
        if _TABLE is None:
            _TABLE = PermissionTable.load()
        return _TABLE


def reload() -> PermissionTable:
    global _TABLE
    with _TABLE_LOCK:
        _TABLE = PermissionTable.load()
        return _TABLE


def set_table(table: PermissionTable | None) -> None:
    """测试用：注入临时权限表。"""
    global _TABLE
    with _TABLE_LOCK:
        _TABLE = table


# ---------------------------------------------------------------------------
# 便捷函数（调用方无需关心单例）
# ---------------------------------------------------------------------------
def resolve_role(principal: str | None) -> str:
    return get_table().resolve_role(principal)


def check(role: str, table: str, action: str = "select") -> CheckResult:
    return get_table().check(role, table, action)


def require(role: str, table: str, action: str = "select") -> CheckResult:
    return get_table().require(role, table, action)


def allowed_tables(role: str, action: str = "select") -> list[str]:
    return get_table().allowed_tables(role, action)


def filter_tables(role: str, tables: Iterable[str], action: str = "select") -> list[str]:
    return get_table().filter_tables(role, tables, action)


def check_tool(role: str, tool_name: str, params: dict[str, Any] | None = None) -> list[CheckResult]:
    return get_table().check_tool(role, tool_name, params)


def summary() -> dict[str, Any]:
    return get_table().summary()
