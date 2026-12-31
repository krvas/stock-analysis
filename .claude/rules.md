# Rules from operator corrections

Each rule a correction produced, and what enforces it. A rule with nothing
enforcing it is a repeat waiting to happen: encode it before adding another.
Delete a row once its mistake can't happen.

| Rule | Enforced by |
| --- | --- |
| Never `git stash` in an agent worktree: `refs/stash` is shared by every worktree, so parallel agents pop and drop each other's entries. Save a patch (`git diff > <scratchpad>/wip.patch`, then `git apply`) or make a WIP commit. | `scripts/stay_in_repo.py` (the Bash `PreToolUse` hook) refuses a `git worktree add` outside `.claude/worktrees/`, and a `git stash` that writes `refs/stash` when it runs there (cwd, `cd` or `git -C`); `tests/test_stay_in_repo.py` replays the stashes agents ran. |
| Jev's decision log outlives the worktree that wrote it: every run appends to the main checkout's `logs/jev/decisions.jsonl`. | `scripts/jev_decide.py` resolves `LOG_PATH` from `git rev-parse --git-common-dir`; `test_a_run_from_a_worktree_logs_to_the_main_checkout` in `tests/test_jev_decide.py` runs from a real worktree. |
| Log every playbook pick, for yourself or a delegate, through the `jev` skill, and tell a delegate that triages review findings to use it. Without `scripts/jev_decide.py` on the branch, say that Jev is unavailable. | The `jev` skill's description opens with those triggers; `test_skill_description_leads_with_the_missed_triggers` in `tests/test_jev_decide.py` fails if an edit buries them. Nothing forces the skill to load: this stays a judgment rule. |
| Every pytest run, `make test` or `.venv/bin/python -m pytest` directly, starts with no `GIT_*` variable; no need to unset them by hand. | `pytest_configure` in `tests/conftest.py` deletes them before any test module is imported; `tests/test_git_env.py` runs pytest with `GIT_EDITOR` and `GIT_DIR` set and fails if a test sees them. |
| `SettingsDecl` holds no per-Setting information; it goes in that Setting's entry (`uses`, or a `Greyed` value in `cannot_honour`). | `tests/test_settings.py::test_settings_decl_holds_no_per_setting_field` fails when `SettingsDecl` gains a field beyond `uses` and `cannot_honour`; the message says where the information goes. |
| `DrawerField` holds only what the drawer renders (`setting`, `value`, `disabled_reason`, `options`); anything derived from the page's Settings is computed by `Settings`. | `tests/test_settings.py::test_drawer_field_holds_only_what_it_renders` fails when `DrawerField` gains another field; the message names `Settings.options`. |
| edgartools term names, and groupings or mappings built from them, live in `src/api/edgartools/standard_terms.py`; other modules import them. | `tests/test_standard_terms_owner.py` fails on a `us-gaap` literal, or a module-level collection of `standard_terms` names, in `src/` outside `src/api/edgartools/`. |
