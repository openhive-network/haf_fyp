"""Every job in .gitlab-ci.yml is routed by runner trust (#140).

A job whose tags lack $RUNNER_TRUST can land on either runner pool, so its protected-ref
runs (publish_tag, publish_images) could run on an untrusted builder that any merge-request
job can take over. On unprotected refs the instance sets no RUNNER_TRUST, so without the
file's own `untrusted` default a job carrying $RUNNER_TRUST would match no runner at all.

The tags a job ends up with are its own, else the nearest `extends:` parent's, else
`default:`'s -- `tags:` replaces, it does not merge. The included templates' hidden jobs
set no `tags:` at the pinned commit (.find_haf_image, the one extended here, included);
common_ci_include pins that commit, so a move fails there first.
"""

from __future__ import annotations

from pathlib import Path

import yaml

from tests.unit import common_ci_include

CI = Path(__file__).resolve().parents[2] / ".gitlab-ci.yml"
KEYWORDS = {"stages", "workflow", "default", "variables", "include"}
TAGS = ["public-runner-docker", "$RUNNER_TRUST"]


def _ci() -> dict:
    return yaml.safe_load(CI.read_text(encoding="utf-8"))


def _tags(ci: dict, name: str):
    job = ci.get(name)
    if not isinstance(job, dict):
        return None
    if "tags" in job:
        return job["tags"]
    parents = job.get("extends") or []
    for parent in reversed([parents] if isinstance(parents, str) else parents):
        found = _tags(ci, parent)
        if found is not None:
            return found
    return None


def test_the_default_routes_by_runner_trust_and_keeps_the_runner_tag() -> None:
    assert _ci()["default"]["tags"] == TAGS


def test_unprotected_refs_fall_back_to_the_untrusted_pool() -> None:
    """A protected instance variable overrides this for protected refs; the value here is
    only what every other ref gets."""
    assert _ci()["variables"]["RUNNER_TRUST"] == "untrusted"
    assert "RUNNER_TRUST" not in common_ci_include.VARIABLES


def test_every_job_carries_runner_trust() -> None:
    ci = _ci()
    assert ci["include"] == common_ci_include.INCLUDE
    jobs = [n for n, j in ci.items() if isinstance(j, dict) and not n.startswith(".") and n not in KEYWORDS]
    assert {"publish_tag", "publish_images", "publish_images_skipped", "find_haf_image"} <= set(jobs)
    unrouted = {}
    for name in jobs:
        tags = _tags(ci, name)
        if tags is None:
            tags = ci["default"]["tags"]
        if "$RUNNER_TRUST" not in tags or "public-runner-docker" not in tags:
            unrouted[name] = tags
    assert not unrouted, "jobs whose tags lack $RUNNER_TRUST or the runner tag: %s" % unrouted
