"""AgentMemory 接口测试：cache_step 写入/FIFO 与 record_task 容量淘汰。

运行：
    python -m pytest tests -q
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

from memory import agent_memory
from memory.agent_memory import AgentMemory


@pytest.fixture()
def mem(tmp_path):
    return AgentMemory("agent_01", root_dir=tmp_path / "memory", cache_max=3, record_max=2)


# ------------------------------------------------------------------ cache_step
def test_cache_step_returns_entry_and_evicts_oldest(mem):
    for index in range(5):
        entry = mem.cache_step(step_question=f"步骤{index}", note=f"备注{index}")
        assert entry["step_question"] == f"步骤{index}"

    assert len(mem.cache) == 3
    assert [item["step_question"] for item in mem.cache] == ["步骤2", "步骤3", "步骤4"]
    assert [item["step_question"] for item in mem.cache[-2:]] == ["步骤3", "步骤4"]


def test_cache_step_persists_and_carries_extra_fields(mem):
    entry = mem.cache_step(step_question="检查 A001", step_alias="t1", params={"a": 1},
                           lesson="裁剪前先筛候选", outcome="failed", plan={"nodes": []})
    saved = json.loads(Path(mem.cache_file).read_text(encoding="utf-8"))
    assert saved[-1] == entry
    assert entry["step_question"] == "检查 A001"
    assert entry["step_alias"] == "t1"
    assert entry["params"] == {"a": 1}
    assert entry["lesson"] == "裁剪前先筛候选"
    assert entry["outcome"] == "failed"
    assert entry["plan"] == {"nodes": []}


def test_cache_step_with_empty_params_still_writes(mem):
    entry = mem.cache_step(step_question="带空参数", params={})
    assert entry["params"] == {}
    assert len(mem.cache) == 1


def test_cache_step_zero_capacity_keeps_cache_empty(tmp_path):
    mem = AgentMemory("agent_01", root_dir=tmp_path / "m", cache_max=0)
    mem.cache_step(step_question="x")
    assert mem.cache == []
    assert json.loads(Path(mem.cache_file).read_text(encoding="utf-8")) == []


def test_render_memory_reads_latest_cache(mem, monkeypatch):
    from config import settings

    monkeypatch.setattr(settings, "AGENT_MEMORY_CACHE_TOP_K", 2)
    for index in range(3):
        mem.cache_step(step_question=f"缓存{index}")
    text = mem.render_memory("缓存")
    assert "近期步骤缓存" in text
    assert "缓存2" in text
    assert "缓存0" not in text


def test_only_cache_step_remains_on_memory(mem):
    """接口要求：缓存只保留 cache_step，读取直接用 cache 列表。"""
    for name in ("push_step", "push_cache", "recent", "_evict_records", "_save_cache"):
        assert not hasattr(mem, name), f"旧接口 {name} 应已删除"
    assert not hasattr(agent_memory, "get_agent_memory")


def test_corrupt_cache_file_does_not_block_startup(tmp_path):
    root = tmp_path / "m"
    root.mkdir(parents=True)
    (root / "cache.json").write_text("not-json", encoding="utf-8")
    mem = AgentMemory("agent_01", root_dir=root, cache_max=2)
    assert mem.cache == []
    mem.cache_step(step_question="恢复写入")
    assert len(mem.cache) == 1


# ------------------------------------------------------------------ record_task
def test_record_task_writes_and_evicts_oldest(mem):
    mem.record_max = 10
    for index in range(4):
        mem.record_task(f"任务{index}", None, "ok", "success")

    # 明确制造写入先后：任务0 最旧、任务3 最新
    for path in mem.record_dir.glob("*.json"):
        record = json.loads(path.read_text(encoding="utf-8"))
        order = int(str(record["question_feat"]).replace("任务", ""))
        stamp = 1_700_000_000 + order
        os.utime(path, (stamp, stamp))

    mem.record_max = 2
    mem.record_task("任务4", None, "ok", "success")

    files = sorted(mem.record_dir.glob("*.json"))
    assert len(files) == 2                 # record_max=2，FIFO 淘汰最旧
    remaining = {json.loads(path.read_text(encoding="utf-8"))["question_feat"] for path in files}
    assert remaining == {"任务3", "任务4"}


def test_record_task_rejects_unknown_outcome(mem):
    with pytest.raises(ValueError):
        mem.record_task("任务", None, "ok", "maybe")


def test_record_task_uncertain_requires_confirmation(mem):
    assert mem.record_task("不确定任务", None, "ok", "uncertain") is None
    assert not any(mem.record_dir.glob("*.json"))
    tid = mem.record_task("不确定任务", None, "ok", "uncertain", confirmed=True)
    assert tid and len(list(mem.record_dir.glob("*.json"))) == 1


def test_record_task_returns_none_without_archiving_when_capacity_is_zero(tmp_path):
    mem = AgentMemory("agent_02", root_dir=tmp_path / "m", cache_max=1, record_max=0)
    assert mem.record_task("任务", None, "ok", "success") is None
    assert list(mem.record_dir.glob("*.json")) == []


def test_record_task_failure_path(mem):
    tid = mem.record_task("失败任务", None, "error", "failed", error="工具报错")
    path = mem.record_dir / f"{tid}.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    assert record["outcome"] == "failed"
    assert record["error"] == "工具报错"
    assert record["ts"]
