"""Verified publication of the shared PythonMF Pages site (legacy MMTX name)."""

from __future__ import annotations

import json
import hashlib
import re
import subprocess
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Sequence
from urllib.parse import quote

from app.codex_appserver import AppServerError


GITHUB_REPOSITORY = "Belisarius-Mila/PythonMF"
PAGES_WORKFLOW = "Samantha Daily 3 AM"
PRODUCTION_URL = "https://belisarius-mila.github.io/PythonMF/"
_GH_BIN = "/usr/local/bin/gh"
_HEAD_RE = re.compile(r"[0-9a-f]{40}")
_RUN_URL_RE = re.compile(r"/actions/runs/(?P<run_id>[1-9][0-9]*)/?$")
_PUBLISH_LOCK = threading.Lock()


class MmtxPagesDeployError(AppServerError):
    """Raised when public MMTX publication cannot be proved end to end."""


CommandRunner = Callable[..., subprocess.CompletedProcess[str]]
SmokeFetcher = Callable[[str], int]
Sleeper = Callable[[float], None]


def _run(
    runner: CommandRunner,
    args: Sequence[str],
    *,
    cwd: Path,
    timeout: float,
) -> str:
    try:
        completed = runner(
            list(args),
            cwd=str(cwd),
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise MmtxPagesDeployError(
            "Publikační operace se nepodařila bezpečně dokončit."
        ) from exc
    if completed.returncode != 0:
        raise MmtxPagesDeployError(
            "Publikační operace selhala; produkce nebyla potvrzena."
        )
    return str(completed.stdout or "").strip()


def _json_command(
    runner: CommandRunner,
    args: Sequence[str],
    *,
    cwd: Path,
    timeout: float = 60.0,
) -> Any:
    raw = _run(runner, args, cwd=cwd, timeout=timeout)
    try:
        return json.loads(raw)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        raise MmtxPagesDeployError(
            "GitHub vrátil neplatný publikační doklad."
        ) from exc


def _git_head(runner: CommandRunner, source_repo: Path) -> str:
    branch = _run(
        runner,
        ["/usr/bin/git", "-C", str(source_repo), "branch", "--show-current"],
        cwd=source_repo,
        timeout=30,
    )
    if branch != "main":
        raise MmtxPagesDeployError("Produkční publikace je dostupná pouze z main.")
    dirty = _run(
        runner,
        [
            "/usr/bin/git",
            "-C",
            str(source_repo),
            "status",
            "--porcelain=v1",
            "--untracked-files=all",
        ],
        cwd=source_repo,
        timeout=30,
    )
    if dirty:
        raise MmtxPagesDeployError("Main není čistý; produkce se nenasadila.")
    head = _run(
        runner,
        ["/usr/bin/git", "-C", str(source_repo), "rev-parse", "HEAD"],
        cwd=source_repo,
        timeout=30,
    ).casefold()
    origin = _run(
        runner,
        ["/usr/bin/git", "-C", str(source_repo), "rev-parse", "origin/main"],
        cwd=source_repo,
        timeout=30,
    ).casefold()
    if not _HEAD_RE.fullmatch(head) or origin != head:
        raise MmtxPagesDeployError(
            "Lokální main a GitHub nejsou shodné; produkce se nenasadila."
        )
    return head


def _successful_deployment(
    runner: CommandRunner,
    *,
    source_repo: Path,
    target_head: str,
) -> dict[str, Any] | None:
    deployments = _json_command(
        runner,
        [
            _GH_BIN,
            "api",
            f"repos/{GITHUB_REPOSITORY}/deployments?environment=github-pages&per_page=20",
        ],
        cwd=source_repo,
    )
    if not isinstance(deployments, list):
        raise MmtxPagesDeployError("GitHub nevrátil seznam Pages nasazení.")
    for deployment in deployments:
        if not isinstance(deployment, dict) or deployment.get("sha") != target_head:
            continue
        deployment_id = deployment.get("id")
        if not isinstance(deployment_id, int) or deployment_id <= 0:
            continue
        statuses = _json_command(
            runner,
            [
                _GH_BIN,
                "api",
                f"repos/{GITHUB_REPOSITORY}/deployments/{deployment_id}/statuses",
            ],
            cwd=source_repo,
        )
        if not isinstance(statuses, list):
            continue
        successful = next(
            (
                item
                for item in statuses
                if isinstance(item, dict) and item.get("state") == "success"
            ),
            None,
        )
        if successful is not None:
            return {
                "deployment_id": deployment_id,
                "production_url": str(
                    successful.get("environment_url") or PRODUCTION_URL
                ),
            }
    return None


def _wait_for_successful_deployment(
    runner: CommandRunner,
    *,
    source_repo: Path,
    target_head: str,
    attempts: int,
    sleeper: Sleeper,
) -> dict[str, Any] | None:
    for attempt in range(max(1, attempts)):
        deployment = _successful_deployment(
            runner,
            source_repo=source_repo,
            target_head=target_head,
        )
        if deployment is not None:
            return deployment
        if attempt + 1 < max(1, attempts):
            sleeper(1.0)
    return None


def _default_smoke_fetcher(url: str) -> int:
    completed = subprocess.run(
        [
            "/usr/bin/curl",
            "--silent",
            "--show-error",
            "--location",
            "--max-time",
            "30",
            "--output",
            "/dev/null",
            "--write-out",
            "%{http_code}",
            url,
        ],
        capture_output=True,
        text=True,
        timeout=35,
        check=False,
    )
    if completed.returncode != 0:
        raise MmtxPagesDeployError("Publikovaná MMTX stránka neodpověděla přes HTTPS.")
    try:
        return int(completed.stdout.strip())
    except ValueError as exc:
        raise MmtxPagesDeployError(
            "Publikovaná MMTX stránka nevrátila platný HTTP stav."
        ) from exc


def verify_existing_pages_run(
    *, source_repo: Path, target_head: str, workflow_run_id: int,
    deployment_id: int, requested_after: str, requested_before: str,
    smoke_path: str, asset_paths: Sequence[str], runner: CommandRunner = subprocess.run,
) -> dict[str, Any]:
    """Read an original Pages attempt only; never dispatch, push or wait/retry it."""
    def aware(value):
        result = datetime.fromisoformat(value)
        if result.tzinfo is None or result.utcoffset() is None:
            raise ValueError("An aware timestamp is required")
        return result

    if not isinstance(asset_paths, (list, tuple)) or not all(isinstance(p, str) for p in asset_paths):
        raise MmtxPagesDeployError('Dodatečné ověření nemá seznam veřejných souborů.')
    assets = tuple(asset_paths)
    if (not isinstance(target_head, str) or not _HEAD_RE.fullmatch(target_head) or type(workflow_run_id) is not int
            or workflow_run_id <= 0 or type(deployment_id) is not int or deployment_id <= 0
            or not isinstance(smoke_path, str) or (smoke_path and not smoke_path.endswith('/'))
            or not 1 <= len(assets) <= 8 or len(set(assets)) != len(assets)
            or 'index.html' not in assets
            or any(not isinstance(p, str) or not re.fullmatch(r'[A-Za-z0-9_./-]+', p)
                   or p.startswith('/') or any(part in {'', '.', '..'} for part in p.split('/'))
                   for p in (smoke_path.rstrip('/'),) if p)
            or any(not isinstance(p, str) or not re.fullmatch(r'[A-Za-z0-9_./-]+', p)
                   or p.startswith('/') or any(part in {'', '.', '..'} for part in p.split('/'))
                   for p in assets)):
        raise MmtxPagesDeployError('Dodatečné ověření nemá přesnou původní identitu a veřejné soubory.')
    repo = Path(source_repo)
    run = _json_command(runner, [_GH_BIN, 'api', f'repos/{GITHUB_REPOSITORY}/actions/runs/{workflow_run_id}'], cwd=repo)
    deployment = _json_command(runner, [_GH_BIN, 'api', f'repos/{GITHUB_REPOSITORY}/deployments/{deployment_id}'], cwd=repo)
    statuses = _json_command(runner, [_GH_BIN, 'api', f'repos/{GITHUB_REPOSITORY}/deployments/{deployment_id}/statuses'], cwd=repo)
    try:
        created = aware(run['created_at'])
        valid = (run['id'] == workflow_run_id and run['name'] == PAGES_WORKFLOW
                 and run['repository']['full_name'] == GITHUB_REPOSITORY
                 and run['head_sha'] == target_head and run['status'] == 'completed'
                 and run['conclusion'] == 'success'
                 and aware(requested_after) <= created <= aware(requested_before)
                 and aware(run['updated_at']) >= created
                 and deployment['id'] == deployment_id and deployment['sha'] == target_head
                 and deployment['environment'] == 'github-pages'
                 and aware(deployment['created_at']) >= created)
        log_prefix = f'https://github.com/{GITHUB_REPOSITORY}/actions/runs/{workflow_run_id}/'
        valid = valid and isinstance(statuses, list) and bool(statuses) and any(
            isinstance(s, dict) and s.get('state') == 'success'
            and s.get('environment_url', '').rstrip('/') == PRODUCTION_URL.rstrip('/')
            and isinstance(s.get('log_url'), str) and s['log_url'].startswith(log_prefix)
            and aware(s['created_at']) >= created for s in statuses)
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise MmtxPagesDeployError('Původní běh a Pages deployment nemají úplný společný důkaz.') from exc
    if not valid:
        raise MmtxPagesDeployError('GitHub nepotvrdil původní Pages běh, commit a deployment.')
    verified, total = [], 0
    for asset in assets:
        path = smoke_path + asset
        blob = target_head + ':docs/' + path
        try:
            size = int(_run(runner, ['/usr/bin/git', '-C', str(repo), 'cat-file', '-s', blob], cwd=repo, timeout=15))
        except ValueError as exc:
            raise MmtxPagesDeployError('Veřejný zdroj nemá platnou velikost.') from exc
        total += size
        if size < 0 or total > 10 * 1024 * 1024:
            raise MmtxPagesDeployError('Veřejné ověření překračuje velikostní mez.')
        try:
            source = runner(['/usr/bin/git', '-C', str(repo), 'show', blob], cwd=str(repo), capture_output=True, timeout=15, check=False)
            public = runner(['/usr/bin/curl', '--silent', '--show-error', '--max-time', '20',
                             '--max-filesize', str(10 * 1024 * 1024), '--proto', '=https',
                             '--write-out', '\n%{http_code}', PRODUCTION_URL + quote(path, safe='/')],
                            capture_output=True, timeout=25, check=False)
            body, separator, status = public.stdout.rpartition(b'\n')
            if (source.returncode or public.returncode or not separator or status != b'200'
                    or len(source.stdout) != size or body != source.stdout):
                raise MmtxPagesDeployError('Veřejný soubor neodpovídá původnímu Pages commitu.')
        except (OSError, subprocess.TimeoutExpired, TypeError, ValueError) as exc:
            raise MmtxPagesDeployError('Veřejný původní Pages výsledek nebyl potvrzený.') from exc
        verified.append({'path':path, 'bytes':size, 'sha256':hashlib.sha256(body).hexdigest()})
    return {'state':'deployed', 'main_head':target_head, 'deployment_target':'github_pages',
            'workflow_run_id':workflow_run_id, 'deployment_id':deployment_id,
            'smoke_http_status':200, 'smoke_path':smoke_path, 'assets':verified,
            'verified_at':datetime.now(timezone.utc).isoformat()}


def publish_mmtx_pages_current_main(
    *,
    source_repo: Path,
    runner: CommandRunner = subprocess.run,
    smoke_fetcher: SmokeFetcher = _default_smoke_fetcher,
    deployment_attempts: int = 30,
    sleeper: Sleeper = time.sleep,
    expected_head: str = "",
    smoke_path: str = "",
) -> dict[str, object]:
    """Publish one clean GitHub-aligned main and prove the Pages deployment."""

    repo = Path(source_repo).resolve()
    if smoke_path not in {"", "colors-numbers/", "to-be-to-have/", "vocabulary-en/", "vocabulary-it/", "vocabulary-fr/"}:
        raise MmtxPagesDeployError("Pages nemají registrovanou HTTP kontrolu aplikace.")
    if not _PUBLISH_LOCK.acquire(blocking=False):
        raise MmtxPagesDeployError("Jiné MMTX nasazení právě probíhá.")
    try:
        target_head = _git_head(runner, repo)
        if expected_head and (not _HEAD_RE.fullmatch(expected_head) or target_head != expected_head):
            raise MmtxPagesDeployError("Pages main se liší od předaného commitu.")
        existing = _successful_deployment(
            runner,
            source_repo=repo,
            target_head=target_head,
        )
        if existing is not None:
            smoke_status = smoke_fetcher(
                f"{existing['production_url']}{smoke_path}?verify={target_head[:12]}"
            )
            if smoke_status != 200:
                raise MmtxPagesDeployError("Publikovaná MMTX stránka neprošla HTTP smoke.")
            if expected_head and _git_head(runner, repo) != expected_head:
                raise MmtxPagesDeployError("Pages main se během publikace změnil.")
            return {
                "status": "already_deployed",
                **({"main_head": target_head, "smoke_path": smoke_path} if expected_head else {}),
                "main_short": target_head[:12],
                "workflow_run_id": 0,
                "deployment_id": int(existing["deployment_id"]),
                "production_url": str(existing["production_url"]),
                "smoke_http_status": smoke_status,
                "redacted": True,
            }

        trigger_output = _run(
            runner,
            [
                _GH_BIN,
                "workflow",
                "run",
                PAGES_WORKFLOW,
                "--repo",
                GITHUB_REPOSITORY,
                "--ref",
                "main",
            ],
            cwd=repo,
            timeout=60,
        )
        match = _RUN_URL_RE.search(trigger_output)
        if match is None:
            raise MmtxPagesDeployError("GitHub nepotvrdil ID spuštěné Pages publikace.")
        run_id = int(match.group("run_id"))
        _run(
            runner,
            [
                _GH_BIN,
                "run",
                "watch",
                str(run_id),
                "--repo",
                GITHUB_REPOSITORY,
                "--exit-status",
            ],
            cwd=repo,
            timeout=1_200,
        )
        run = _json_command(
            runner,
            [
                _GH_BIN,
                "run",
                "view",
                str(run_id),
                "--repo",
                GITHUB_REPOSITORY,
                "--json",
                "databaseId,headSha,status,conclusion,url",
            ],
            cwd=repo,
        )
        if (
            not isinstance(run, dict)
            or run.get("databaseId") != run_id
            or run.get("headSha") != target_head
            or run.get("status") != "completed"
            or run.get("conclusion") != "success"
        ):
            raise MmtxPagesDeployError(
                "Pages workflow nedoložil úspěšné nasazení auditovaného main."
            )
        deployment = _wait_for_successful_deployment(
            runner,
            source_repo=repo,
            target_head=target_head,
            attempts=deployment_attempts,
            sleeper=sleeper,
        )
        if deployment is None:
            raise MmtxPagesDeployError(
                "Workflow skončil, ale produkční Pages deployment není potvrzený."
            )
        smoke_status = smoke_fetcher(
            f"{deployment['production_url']}{smoke_path}?verify={target_head[:12]}"
        )
        if smoke_status != 200:
            raise MmtxPagesDeployError("Publikovaná MMTX stránka neprošla HTTP smoke.")
        if expected_head and _git_head(runner, repo) != expected_head:
            raise MmtxPagesDeployError("Pages main se během publikace změnil.")
        return {
            "status": "deployed",
            **({"main_head": target_head, "smoke_path": smoke_path} if expected_head else {}),
            "main_short": target_head[:12],
            "workflow_run_id": run_id,
            "deployment_id": int(deployment["deployment_id"]),
            "production_url": str(deployment["production_url"]),
            "smoke_http_status": smoke_status,
            "redacted": True,
        }
    finally:
        _PUBLISH_LOCK.release()
