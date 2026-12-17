"""The two task prompts (DAILY_TASK_PROMPT.md, SATURDAY_TASK_PROMPT.md, card Q-22): every command they name is in
this repository, they call the repository's code and no copy of the tracker, and they keep the lines the owner's
rulings ask for (hold on no signal, never trade, never edit rules, never paste keys)."""
import os
import re

import pytest

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROMPTS = ["DAILY_TASK_PROMPT.md", "SATURDAY_TASK_PROMPT.md"]


def text(name):
    return open(os.path.join(REPO, name), encoding="utf-8").read()


def instructions(name):
    """The prompt without the notes for the owner at its end."""
    return text(name).split("## Notes for the owner")[0]


def code_blocks(name):
    return re.findall(r"```\n(.*?)```", instructions(name), re.S)


@pytest.mark.parametrize("name", PROMPTS)
def test_every_python_script_the_prompt_runs_is_in_the_repository(name):
    scripts = set()
    for block in code_blocks(name):
        scripts |= set(re.findall(r"python ([\w./-]+\.py)", block))
    assert scripts, name
    for script in scripts:
        assert os.path.exists(os.path.join(REPO, script)), f"{name} runs {script}, which is not in the repository"
    assert "weekly_watch.py" not in scripts                 # the tracker is only reached through daily_run.py


@pytest.mark.parametrize("name", PROMPTS)
def test_the_prompt_keeps_the_rules_of_the_owner(name):
    body = instructions(name)
    for line in ["Never trade", "Never edit a rule", "Never get around a `no_signal`", "Never print, paste, store or commit an API key",
                 "Never edit `live/ledger.jsonl` by hand", "Never force a push"]:
        assert line in body, (name, line)
    assert "copy of the tracker" in body                    # a copied tracker skips the stale-data checks
    assert "git push --force" not in body and "--today" not in "".join(code_blocks(name))
    assert "—" not in text(name)                            # no em dash


def test_the_daily_prompt_runs_the_daily_run_and_commits_only_the_ledger():
    blocks = "".join(code_blocks("DAILY_TASK_PROMPT.md"))
    assert "python daily_run.py >" in blocks and "python ledger.py verify" in blocks
    assert "git add live/ledger.jsonl" in blocks and not re.search(r"git add (\.|-A)\s", blocks)
    assert "Hold the current position. Do not trade on old data." in text("DAILY_TASK_PROMPT.md")


def test_the_saturday_prompt_reads_the_ledger_and_runs_no_copied_code():
    body = instructions("SATURDAY_TASK_PROMPT.md")
    blocks = "".join(code_blocks("SATURDAY_TASK_PROMPT.md"))
    assert "python weekly_recap.py >" in blocks and "python drift_report.py --month" in blocks
    assert "If your instructions outside this file hold any Python code, or a copy of `weekly_watch.py`, do not run it." in body
    assert "docs/STALE-DATA-PROTOCOL.md" in body
    assert "git add live/ledger.jsonl" in blocks and not re.search(r"git add (\.|-A)\s", blocks)


def test_a_refused_push_is_followed_by_one_rebase_and_never_by_a_force():
    """N2. Someone pushing to the branch during the run must not cost the day's record."""
    blocks = "\n".join(code_blocks("DAILY_TASK_PROMPT.md"))
    assert "git pull --rebase origin claude/fervent-wright-ohfkgj" in blocks
    body = text("DAILY_TASK_PROMPT.md")
    assert "do not rebase" not in body and "Do this once only." in body and "git rebase --abort" in body
    assert "git pull --rebase" in text("SATURDAY_TASK_PROMPT.md")
    for name in ["DAILY_TASK_PROMPT.md", "SATURDAY_TASK_PROMPT.md"]:
        assert "--force" not in "\n".join(code_blocks(name)) and "Never force a push" in text(name)
