import re
import tomllib

import pytest
import yaml

from conftest import ROOT

MISE = [".mise.toml", "template/.mise.toml"]
HOOKS = [".lefthook.yml", "template/.lefthook.yml"]
# yamllint comes from uv.lock here and from uvx in projects, not from mise.
TOOLS_OUTSIDE_MISE = {"yamllint"}
# A task can name what it checks rather than the command it runs.
TASK_TOOLS = {"template": "copier"}


def _tools(config: dict) -> set[str]:
    """The command names of the tools: the last part of each name, such as rumdl of aqua:rvben/rumdl."""
    return {re.split(r"[:/]", tool)[-1] for tool in config["tools"]} | TOOLS_OUTSIDE_MISE


@pytest.mark.parametrize("path", MISE)
def test_task_names(path: str):
    """lint:<tool> and fmt:<tool> name a tool and say what they check; every fmt has its lint; lint and fmt run all."""
    config = tomllib.loads((ROOT / path).read_text(encoding="utf-8"))
    tasks = config["tasks"]
    for name, task in tasks.items():
        kind, _, tool = name.partition(":")
        if kind not in ("lint", "fmt") or not tool:
            continue
        command = TASK_TOOLS.get(tool, tool)
        assert command in _tools(config), f"{path}: {name} names no tool"
        verb = "Lint" if kind == "lint" else "Fix"
        assert re.fullmatch(rf"{verb} .+ with {command}( .+)?", task["description"], re.I), f"{path}: {name}"
        if kind == "fmt":
            assert f"lint:{tool}" in tasks, f"{path}: {name} has no lint:{tool}"
    assert tasks["lint"]["depends"] == ["lint:*"] and tasks["fmt"]["depends"] == ["fmt:*"], path


@pytest.mark.parametrize("path", HOOKS)
def test_hook_job_names(path: str):
    """Hook jobs have names of their own, and a job that runs a lint or fmt task has the name of its tool."""
    for hook in yaml.safe_load((ROOT / path).read_text(encoding="utf-8")).values():
        if not isinstance(hook, dict):
            continue
        names = [job["name"] for job in hook.get("jobs", [])]
        assert len(names) == len(set(names)), f"{path}: {names}"
        for job in hook.get("jobs", []):
            task = re.fullmatch(r"mise run (?:lint|fmt):(\S+)", job.get("run", ""))
            assert not task or job["name"] == task[1], f"{path}: job {job['name']} runs {job['run']}"
