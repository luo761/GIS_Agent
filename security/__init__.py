"""安全模块：问题合法性判定 + 用户权限表。

- `question_guard`：阶段① 的“问题不合法”领域判定与澄清追问（不新增流水线阶段）；
- `permissions`：按用户类别（角色）定义并校验对具体数据表的增删改查权限。
"""
from security import question_guard, permissions  # noqa: F401

__all__ = ["question_guard", "permissions"]
