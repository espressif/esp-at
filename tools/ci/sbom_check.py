#!/usr/bin/env python3
#
# SPDX-FileCopyrightText: 2026 Espressif Systems (Shanghai) CO LTD
# SPDX-License-Identifier: Apache-2.0

"""Scan generated ESP-AT SBOM (.spdx) files for CVEs, output HTML reports,
and send a summary notification via WeCom (Enterprise WeChat) webhook.
"""

import argparse
import concurrent.futures
import datetime
import http.client
import json
import os
import pathlib
import re
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional, Tuple

import yaml

try:
    import sbom_html_report
except ImportError:
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
    import sbom_html_report

WECOM_MAX_BYTES = 4000
# A clean clone of esp-nvd-mirror took ~395 s on CI runners; 600 s gives ~1.5x
# headroom. When NVDAPIKEY is unset and both sync attempts fail, per-target and
# total scan timeouts below ensure reports and alerts finish within the 2h job limit.
SYNC_DB_TIMEOUT_S = 600
PER_TARGET_TIMEOUT_S = 300
TOTAL_SCAN_BUDGET_S = 6000
UPSTREAM_EXCLUDED_CVES_URL = (
    'https://raw.githubusercontent.com/espressif/esp-idf-sbom/master/excluded_cves.yaml'
)
UPSTREAM_EXCLUDED_CVES_CACHE = pathlib.Path.home() / '.esp-idf-sbom' / 'excluded_cves.yaml'
SEVERITY_ORDER = ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'NONE', 'UNKNOWN')


def log_info(msg: str) -> None:
    print(f'[INFO] {msg}', flush=True)


def log_warn(msg: str) -> None:
    print(f'[WARN] {msg}', file=sys.stderr, flush=True)


def log_error(msg: str) -> None:
    print(f'[ERROR] {msg}', file=sys.stderr, flush=True)


class _CiYamlLoader(yaml.SafeLoader):
    pass


_CiYamlLoader.add_constructor('!reference', lambda loader, node: None)


def _load_ci_yaml(path: pathlib.Path) -> Dict[str, Any]:
    with path.open(encoding='utf-8') as f:
        data = yaml.load(f, Loader=_CiYamlLoader)
    if not isinstance(data, dict):
        raise ValueError(f'CI file {path} must contain a YAML mapping')
    return data


def derive_expected_targets_from_ci(repo_root: pathlib.Path) -> List[str]:
    """Derive expected release firmware build jobs from .gitlab/ci/build.yml.

    Respects NEED_COMPILE_<CHIP>=1 environment variables so single-chip manual
    runs do not report unselected chips as missing.
    """
    build_yml = repo_root / '.gitlab' / 'ci' / 'build.yml'
    build_cfg = _load_ci_yaml(build_yml)
    includes = build_cfg.get('include')
    if not isinstance(includes, list):
        raise ValueError(f'No include list found in {build_yml}')

    chip_entries: List[Tuple[str, pathlib.Path]] = []
    for entry in includes:
        local = entry if isinstance(entry, str) else (entry.get('local') if isinstance(entry, dict) else None)
        if not isinstance(local, str):
            continue
        match = re.fullmatch(r'build_(esp32[a-z0-9]*)\.yml', pathlib.Path(local).name)
        if match:
            chip_entries.append((match.group(1).upper(), repo_root / local))

    selected_chips = {
        chip for chip, _ in chip_entries if os.environ.get(f'NEED_COMPILE_{chip}') == '1'
    }

    targets: List[str] = []
    for chip, chip_file in chip_entries:
        if selected_chips and chip not in selected_chips:
            continue
        chip_cfg = _load_ci_yaml(chip_file)
        for name, job in chip_cfg.items():
            if name.startswith('.') or not isinstance(job, dict) or 'rules' in job:
                continue
            extends = job.get('extends', [])
            if isinstance(extends, str):
                extends = [extends]
            if isinstance(extends, list) and '.rules:build:build_project' in extends:
                targets.append(name)

    return sorted(set(targets))


def format_target_name(job_name: str) -> str:
    """Format CI job name into readable AT firmware name (e.g. esp32c3_mini_1_at -> ESP32-C3-MINI-1)."""
    name = job_name[:-3] if job_name.endswith('_at') else job_name
    name = name.replace('_', '-')
    name = re.sub(r'^esp32([a-z][0-9]+)', r'esp32-\1', name, flags=re.IGNORECASE)
    return name.upper()


def _plural(count: int, singular: str, plural: str) -> str:
    return f'{count} {singular if count == 1 else plural}'


def read_idf_version_info(repo_root: pathlib.Path) -> Tuple[str, str]:
    """Read ESP-IDF (ref, short_commit) from a representative module IDF_VERSION."""
    idf_ver_file = repo_root / 'module_config' / 'module_esp32c3_default' / 'IDF_VERSION'
    if not idf_ver_file.is_file():
        return 'unknown', ''

    kv: Dict[str, str] = {}
    for raw_line in idf_ver_file.read_text(encoding='utf-8').splitlines():
        line = raw_line.strip()
        if ':' in line:
            key, val = line.split(':', 1)
            kv[key.strip()] = val.strip()

    ref = kv.get('branch') or kv.get('tag') or 'unknown'
    commit = kv.get('commit', '')
    return ref, commit[:8]


def _stop_process_group(proc: subprocess.Popen) -> None:
    """Gracefully terminate a process group so child git processes release locks."""
    try:
        os.killpg(proc.pid, signal.SIGTERM)
    except ProcessLookupError:
        return
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait()


def sync_local_nvd_db(retries: int = 2) -> bool:
    """Sync local NVD git mirror via esp-idf-sbom sync-db."""
    mirror = pathlib.Path.home() / '.esp-idf-sbom' / 'nvd'
    for attempt in range(1, retries + 1):
        log_info(f'Syncing local NVD mirror (attempt {attempt}/{retries})...')
        # Drop any incomplete mirror directory so sync-db does a clean clone
        # rather than fetching into a broken repo or hitting leftover lock files.
        if mirror.exists():
            head = subprocess.run(
                ['git', '--git-dir', str(mirror), 'rev-parse', '--quiet', '--verify', 'HEAD'],
                capture_output=True,
                check=False,
            )
            if head.returncode != 0:
                shutil.rmtree(mirror, ignore_errors=True)

        # Start in its own session so a timeout terminates child git processes too.
        proc = subprocess.Popen(
            ['esp-idf-sbom', '--no-color', '--no-progress', 'sync-db'],
            start_new_session=True,
        )
        try:
            rc = proc.wait(timeout=SYNC_DB_TIMEOUT_S)
            if rc == 0:
                log_info('Local NVD mirror synced successfully.')
                return True
            log_warn(f'esp-idf-sbom sync-db exited with code {rc}')
        except subprocess.TimeoutExpired:
            log_warn(f'esp-idf-sbom sync-db timed out after {SYNC_DB_TIMEOUT_S}s')
            _stop_process_group(proc)
        if attempt < retries:
            time.sleep(5)
    return False


def _fetch_upstream_excluded_cves() -> Tuple[Dict[str, Any], Optional[str]]:
    """Fetch upstream esp-idf-sbom excluded_cves.yaml once (with disk cache fallback).

    Returns (exclusions_dict, warning_message_or_none).
    """
    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(UPSTREAM_EXCLUDED_CVES_URL, timeout=30) as resp:
                raw = resp.read()
            data = yaml.safe_load(raw.decode('utf-8')) or {}
            if isinstance(data, dict):
                try:
                    UPSTREAM_EXCLUDED_CVES_CACHE.parent.mkdir(parents=True, exist_ok=True)
                    UPSTREAM_EXCLUDED_CVES_CACHE.write_bytes(raw)
                except OSError:
                    pass
                return data, None
        except (urllib.error.URLError, http.client.HTTPException, TimeoutError, yaml.YAMLError, OSError) as exc:
            log_warn(f'Failed to fetch upstream excluded_cves.yaml (attempt {attempt}/3): {exc}')
            if attempt < 3:
                time.sleep(2)

    if UPSTREAM_EXCLUDED_CVES_CACHE.is_file():
        try:
            cached = yaml.safe_load(UPSTREAM_EXCLUDED_CVES_CACHE.read_text(encoding='utf-8')) or {}
            if isinstance(cached, dict):
                warn = 'Upstream excluded_cves.yaml fetch failed; used cached copy.'
                log_warn(warn)
                return cached, warn
        except (OSError, yaml.YAMLError) as exc:
            log_warn(f'Cannot read cached upstream excluded_cves.yaml: {exc}')

    warn = 'Failed to fetch upstream excluded_cves.yaml and no local cache is available; some upstream exclusions may be missing.'
    log_warn(warn)
    return {}, warn


def prepare_excluded_cves(
    local_path: pathlib.Path,
    output_dir: pathlib.Path,
) -> Tuple[str, Optional[int], Optional[pathlib.Path], Optional[str]]:
    """Fetch upstream exclusions once, merge local excluded_cves.yaml on top,
    and expose the combined list to all worker subprocesses via an in-memory file.

    Pre-fetching once avoids concurrent workers racing to write ~/.esp-idf-sbom/excluded_cves.yaml.
    Returns (override_file_path, memfd_to_close, temp_file_to_unlink, warning_or_none).
    """
    local: Dict[str, Any] = {}
    if local_path.is_file():
        try:
            parsed = yaml.safe_load(local_path.read_text(encoding='utf-8')) or {}
        except (OSError, yaml.YAMLError) as exc:
            raise ValueError(f'Cannot parse local excluded CVEs file {local_path}: {exc}') from exc
        if not isinstance(parsed, dict):
            raise ValueError(f'Local excluded CVEs file {local_path} must be a YAML mapping keyed by CVE ID')
        local = parsed

    merged, warn = _fetch_upstream_excluded_cves()
    if local:
        merged.update(local)
        log_info(f'Merged {len(local)} local CVE exclusion(s) from {local_path} (total={len(merged)}).')
    else:
        log_info(f'Loaded {len(merged)} upstream CVE exclusion(s).')

    payload = yaml.safe_dump(merged, sort_keys=False).encode('utf-8')

    if hasattr(os, 'memfd_create'):
        fd = os.memfd_create('esp_at_excluded_cves')
        os.write(fd, payload)
        os.lseek(fd, 0, os.SEEK_SET)
        return f'/proc/self/fd/{fd}', fd, None, warn

    output_dir.mkdir(parents=True, exist_ok=True)
    tmp_path = output_dir / '.merged_excluded_cves.yaml'
    tmp_path.write_bytes(payload)
    return str(tmp_path), None, tmp_path, warn


def run_sbom_check(
    spdx_path: pathlib.Path,
    use_local_db: bool,
    excluded_cves_override: Optional[str] = None,
    pass_fd: Optional[int] = None,
    deadline: Optional[float] = None,
) -> Tuple[bool, Optional[Dict[str, Any]], str]:
    """Run a single esp-idf-sbom check --format json pass for one SBOM file.

    Returns (ok, json_data, error_message).
    Note: esp-idf-sbom check returns 0 when no CVE is found and 1 when CVEs are found.
    """
    timeout_s: float = PER_TARGET_TIMEOUT_S
    if deadline is not None:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return False, None, 'skipped because total scan time budget was exceeded'
        timeout_s = min(timeout_s, remaining)

    cmd = ['esp-idf-sbom', '--no-color', '--no-progress', 'check']
    if use_local_db:
        cmd += ['--local-db', '--no-sync-db']
    cmd += ['--format', 'json', str(spdx_path)]

    env = dict(os.environ)
    if excluded_cves_override:
        env['SBOM_EXCLUDED_CVES_FILE'] = excluded_cves_override
    pass_fds = (pass_fd,) if pass_fd is not None else ()

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
        pass_fds=pass_fds,
        start_new_session=True,
    )
    try:
        stdout, stderr = proc.communicate(timeout=timeout_s)
    except subprocess.TimeoutExpired:
        _stop_process_group(proc)
        return False, None, f'check timed out after {int(timeout_s)}s'

    if proc.returncode not in (0, 1):
        err = (stderr or stdout or '').strip()
        return False, None, f'check failed (rc={proc.returncode}): {err}'

    try:
        data = json.loads(stdout)
    except json.JSONDecodeError as exc:
        return False, None, f'failed to parse esp-idf-sbom JSON output: {exc}'

    return True, data, ''


def severity_rank(severity: str) -> int:
    sev = (severity or 'UNKNOWN').upper()
    try:
        return SEVERITY_ORDER.index(sev)
    except ValueError:
        return len(SEVERITY_ORDER)


def aggregate_results(
    expected_targets: List[str],
    sbom_dir: pathlib.Path,
    use_local_db: bool,
    excluded_cves_override: Optional[str] = None,
    pass_fd: Optional[int] = None,
    deadline: Optional[float] = None,
) -> Tuple[Dict[str, Any], Dict[str, Dict[str, Any]]]:
    """Scan all discovered/expected .spdx files and aggregate vulnerability metrics.

    Returns (aggregated_result, per_target_raw_json_map).
    """
    discovered = sorted(p.stem for p in sbom_dir.glob('*.spdx')) if sbom_dir.is_dir() else []
    target_list: List[str] = []
    for name in expected_targets:
        if name and name not in target_list:
            target_list.append(name)
    for name in discovered:
        if name not in target_list:
            target_list.append(name)

    present_targets = [t for t in target_list if (sbom_dir / f'{t}.spdx').is_file()]
    scan_outputs: Dict[str, Tuple[bool, Optional[Dict[str, Any]], str]] = {}

    # Local NVD mirror is read-only after sync-db, so parallel workers speed up
    # multi-firmware scans significantly. Online NVD API stays sequential to respect rate limits.
    max_workers = min(os.cpu_count() or 4, 8) if use_local_db else 1
    if present_targets:
        log_info(f'Scanning {len(present_targets)} SBOM file(s) with {max_workers} worker(s)...')
        if max_workers > 1 and len(present_targets) > 1:
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_map = {
                    executor.submit(
                        run_sbom_check,
                        sbom_dir / f'{t}.spdx',
                        use_local_db,
                        excluded_cves_override,
                        pass_fd,
                        deadline,
                    ): t
                    for t in present_targets
                }
                for fut in concurrent.futures.as_completed(future_map):
                    target = future_map[fut]
                    scan_outputs[target] = fut.result()
        else:
            for target in present_targets:
                scan_outputs[target] = run_sbom_check(
                    sbom_dir / f'{target}.spdx',
                    use_local_db,
                    excluded_cves_override,
                    pass_fd,
                    deadline,
                )

    target_results: List[Dict[str, Any]] = []
    per_target_data: Dict[str, Dict[str, Any]] = {}
    unique_cves: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
    unique_excluded: Dict[Tuple[str, str, str], Dict[str, Any]] = {}
    database_desc = ''
    tool_version = ''

    for target in target_list:
        spdx_path = sbom_dir / f'{target}.spdx'
        if target not in scan_outputs:
            log_error(f'Missing SBOM artifact for {target}: {spdx_path}')
            target_results.append({
                'target': target,
                'status': 'MISSING',
                'packages_count': 0,
                'cpe_packages_count': 0,
                'skipped_packages_count': 0,
                'cve_count': 0,
                'excluded_count': 0,
                'error': 'SBOM artifact not found (upstream build may have failed)',
            })
            continue

        ok, data, err = scan_outputs[target]
        if not ok or data is None:
            log_error(f'Scan failed for {target}: {err}')
            target_results.append({
                'target': target,
                'status': 'ERROR',
                'packages_count': 0,
                'cpe_packages_count': 0,
                'skipped_packages_count': 0,
                'cve_count': 0,
                'excluded_count': 0,
                'error': err,
            })
            continue

        per_target_data[target] = data

        if not database_desc:
            database_desc = data.get('database', '')
        if not tool_version:
            tool_info = data.get('tool', {})
            tool_version = tool_info.get('version', '')

        records = data.get('records', [])
        vuln_records = sbom_html_report.dedupe_cve_records(
            [r for r in records if r.get('vulnerable') == 'YES']
        )
        excl_records = sbom_html_report.dedupe_cve_records(
            [r for r in records if r.get('vulnerable') == 'EXCLUDED']
        )
        skipped_records = [r for r in records if r.get('vulnerable') == 'SKIPPED']
        pkgs_count = data.get('cves_summary', {}).get('packages_count', 0)
        cpe_pkgs_count = len({
            r.get('pkg_name', '')
            for r in records
            if r.get('vulnerable') in ('YES', 'MAYBE', 'EXCLUDED', 'NO')
        })
        skipped_pkgs_count = len({r.get('pkg_name', '') for r in skipped_records})

        for rec in excl_records:
            cve_id = rec.get('cve_id', '')
            pkg_name = rec.get('pkg_name', '')
            pkg_ver = rec.get('pkg_version', '')
            if cve_id:
                ex_key = (cve_id, pkg_name, pkg_ver)
                if ex_key not in unique_excluded:
                    unique_excluded[ex_key] = {
                        'cve_id': cve_id,
                        'pkg_name': pkg_name,
                        'pkg_version': pkg_ver,
                        'severity': (rec.get('cvss_base_severity') or 'UNKNOWN').upper(),
                        'score': rec.get('cvss_base_score') or '',
                        'link': rec.get('cve_link') or f'https://nvd.nist.gov/vuln/detail/{cve_id}',
                        'reason': rec.get('exclude_reason') or '',
                        'vex_justification': rec.get('vex_justification') or '',
                    }

        for rec in vuln_records:
            cve_id = rec.get('cve_id', '')
            pkg_name = rec.get('pkg_name', '')
            pkg_ver = rec.get('pkg_version', '')
            key = (cve_id, pkg_name, pkg_ver)
            if key not in unique_cves:
                unique_cves[key] = {
                    'cve_id': cve_id,
                    'pkg_name': pkg_name,
                    'pkg_version': pkg_ver,
                    'severity': (rec.get('cvss_base_severity') or 'UNKNOWN').upper(),
                    'score': rec.get('cvss_base_score') or '',
                    'cvss_version': rec.get('cvss_version') or '',
                    'cvss_vector': rec.get('cvss_vector_string') or '',
                    'cpe': rec.get('cpe') or '',
                    'description': rec.get('cve_desc') or '',
                    'kev': bool(rec.get('kev_added')),
                    'link': rec.get('cve_link') or f'https://nvd.nist.gov/vuln/detail/{cve_id}',
                    'targets': [],
                }
            else:
                new_cpe = rec.get('cpe') or ''
                if new_cpe:
                    existing_cpes = [c.strip() for c in unique_cves[key]['cpe'].split(',') if c.strip()]
                    for cpe_item in [c.strip() for c in new_cpe.split(',') if c.strip()]:
                        if cpe_item not in existing_cpes:
                            existing_cpes.append(cpe_item)
                    unique_cves[key]['cpe'] = ', '.join(existing_cpes)
            if target not in unique_cves[key]['targets']:
                unique_cves[key]['targets'].append(target)

        status = 'VULNERABLE' if vuln_records else 'PASS'
        target_results.append({
            'target': target,
            'status': status,
            'packages_count': pkgs_count,
            'cpe_packages_count': cpe_pkgs_count,
            'skipped_packages_count': skipped_pkgs_count,
            'cve_count': len(vuln_records),
            'excluded_count': len(excl_records),
            'error': '',
        })
        log_info(
            f'Finished {target}: status={status}, packages={pkgs_count} '
            f'(cpe={cpe_pkgs_count}, no-cpe={skipped_pkgs_count}), '
            f'cves={len(vuln_records)}, excluded={len(excl_records)}'
        )

    sorted_cves = sorted(
        unique_cves.values(),
        key=lambda item: (
            0 if item['kev'] else 1,
            severity_rank(item['severity']),
            -float(item['score'] or 0.0),
            item['cve_id'],
        ),
    )

    sorted_excluded = sorted(
        unique_excluded.values(),
        key=lambda item: (
            severity_rank(item['severity']),
            -float(item['score'] or 0.0),
            item['cve_id'],
        ),
    )

    severity_counts = {sev: 0 for sev in SEVERITY_ORDER}
    kev_count = 0
    for item in sorted_cves:
        sev = item['severity'] if item['severity'] in severity_counts else 'UNKNOWN'
        severity_counts[sev] += 1
        if item['kev']:
            kev_count += 1

    return {
        'timestamp': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC'),
        'database': database_desc,
        'tool_version': tool_version,
        'targets': target_results,
        'cves': sorted_cves,
        'excluded_cves': sorted_excluded,
        'severity_counts': severity_counts,
        'kev_count': kev_count,
        'excluded_cves_count': len(sorted_excluded),
    }, per_target_data


def _utf8_len(text: str) -> int:
    return len(text.encode('utf-8'))


def _truncate_str(text: str, max_chars: int) -> str:
    clean = ' '.join(text.split())
    if len(clean) <= max_chars:
        return clean
    return clean[:max_chars - 3].rstrip() + '...'


def build_wecom_markdown(result: Dict[str, Any], idf_ref: str, idf_commit: str) -> str:
    """Build a WeCom markdown message strictly within WeCom's 4096-byte UTF-8 limit."""
    branch = os.environ.get('CI_COMMIT_REF_NAME', 'local')
    commit = sbom_html_report.get_commit_short_sha()
    pipeline_url = os.environ.get('CI_PIPELINE_URL', '')
    job_url = os.environ.get('CI_JOB_URL', '')

    targets = result['targets']
    cves = result['cves']
    failed_targets = [t for t in targets if t['status'] in ('MISSING', 'ERROR')]
    pass_count = sum(1 for t in targets if t['status'] == 'PASS')
    vuln_target_count = sum(1 for t in targets if t['status'] == 'VULNERABLE')
    total_targets = len(targets)

    has_issue = (total_targets == 0) or bool(failed_targets) or bool(cves)
    if not has_issue:
        header = '### ESP-AT SBOM scan (<font color="info">PASS, 0 CVEs</font>)'
    else:
        parts = []
        if cves:
            parts.append(f'{_plural(len(cves), "CVE", "CVEs")} Found')
        if failed_targets:
            parts.append(_plural(len(failed_targets), 'Target Error', 'Target Errors'))
        if total_targets == 0:
            parts.append('No SBOM Artifacts')
        detail = ', '.join(parts)
        header = f'### ESP-AT SBOM scan (<font color="warning">WARNING, {detail}</font>)'

    idf_line = f'`{idf_ref}` (`{idf_commit}`)' if idf_commit else f'`{idf_ref}`'
    sev = result['severity_counts']

    meta_lines = [header]
    if job_url:
        reports_url = f'{job_url}/artifacts/browse/sbom_reports'
        meta_lines.append(f'> reports: [{reports_url}]({reports_url})')
    if pipeline_url:
        meta_lines.append(f'> pipeline: [{pipeline_url}]({pipeline_url})')
    meta_lines += [
        f'> branch: `{branch}` (`{commit}`)',
        f'> esp-idf: {idf_line}',
        f'> targets: {total_targets} total ({pass_count} clean, {vuln_target_count} vulnerable, {len(failed_targets)} error)',
        f'> CVEs: CRITICAL: {sev["CRITICAL"]}, HIGH: {sev["HIGH"]}, MEDIUM: {sev["MEDIUM"]}, '
        f'LOW: {sev["LOW"]}, KEV: {result["kev_count"]}, Excluded: {result["excluded_cves_count"]}',
    ]

    # Reserve space for omission notes so body truncation never drops metadata/links.
    omission_reserve = 220
    fixed_bytes = _utf8_len('\n'.join(meta_lines))
    body_budget = max(0, WECOM_MAX_BYTES - fixed_bytes - omission_reserve)

    body_lines: List[str] = []
    used_bytes = 0

    def try_append(line: str, budget: int) -> bool:
        nonlocal used_bytes
        cost = _utf8_len('\n' + line)
        if used_bytes + cost > budget:
            return False
        body_lines.append(line)
        used_bytes += cost
        return True

    # If both failed targets and CVEs exist, cap failed target output at half the
    # body budget so CVE details still have room.
    err_budget = body_budget // 2 if (failed_targets and cves) else body_budget

    if failed_targets:
        if try_append('', err_budget) and try_append('**Failed / Missing Targets:**', err_budget):
            omitted_err = 0
            for idx, t in enumerate(failed_targets):
                fw_name = format_target_name(t['target'])
                short_err = _truncate_str(t['error'], 80)
                line = f'- `{fw_name}` (<font color="warning">{t["status"]}</font>) {short_err}'
                if not try_append(line, err_budget):
                    omitted_err = len(failed_targets) - idx
                    break
            if omitted_err > 0:
                body_lines.append(
                    f'- <font color="comment">... {_plural(omitted_err, "more failed target", "more failed targets")}; '
                    f'see reports for details.</font>'
                )
        else:
            body_lines.append('')
            body_lines.append(
                f'- <font color="comment">{_plural(len(failed_targets), "failed target", "failed targets")}; '
                f'see reports for details.</font>'
            )

    if cves:
        if try_append('', body_budget) and try_append('**Unexcluded CVEs:**', body_budget):
            omitted_cves = 0
            for idx, item in enumerate(cves):
                sev_score = f'{item["severity"]}, {item["score"]}' if item['score'] else item['severity']
                sev_label = f'**{sev_score}**'
                if item['severity'] in ('CRITICAL', 'HIGH'):
                    sev_label = f'<font color="warning">{sev_label}</font>'
                kev_tag = ' <font color="warning">**[KEV]**</font>' if item['kev'] else ''
                fw_list = ', '.join(format_target_name(name) for name in item['targets'])
                cve_block = (
                    f'- [{item["cve_id"]}]({item["link"]}) ({sev_label}){kev_tag} '
                    f'`{item["pkg_name"]}@{item["pkg_version"]}`\n'
                    f'  <font color="comment">({fw_list})</font>'
                )
                if not try_append(cve_block, body_budget):
                    omitted_cves = len(cves) - idx
                    break
            if omitted_cves > 0:
                body_lines.append(
                    f'- <font color="comment">... {_plural(omitted_cves, "more CVE", "more CVEs")}; '
                    f'see reports for full list.</font>'
                )
        else:
            body_lines.append('')
            body_lines.append(
                f'- <font color="comment">... {_plural(len(cves), "CVE", "CVEs")}; '
                f'see reports for full list.</font>'
            )

    content = '\n'.join(meta_lines + body_lines)

    # Final defensive byte-length guard.
    encoded = content.encode('utf-8')
    if len(encoded) > WECOM_MAX_BYTES:
        content = encoded[:WECOM_MAX_BYTES - 32].decode('utf-8', errors='ignore').rstrip() + '\n...(truncated)'
    return content


def print_console_summary(result: Dict[str, Any], idf_ref: str, idf_commit: str) -> None:
    """Print a concise plain-text summary to CI job logs."""
    sev = result['severity_counts']
    targets = result['targets']
    pass_count = sum(1 for t in targets if t['status'] == 'PASS')
    vuln_count = sum(1 for t in targets if t['status'] == 'VULNERABLE')
    err_count = sum(1 for t in targets if t['status'] in ('MISSING', 'ERROR'))
    idf_display = f'{idf_ref} ({idf_commit})' if idf_commit else idf_ref

    print('\n=== ESP-AT SBOM Security Scan Summary ===', flush=True)
    print(f'ESP-IDF : {idf_display}', flush=True)
    print(f'Database: {result["database"] or "unknown"}', flush=True)
    print(f'Targets : {len(targets)} total ({pass_count} clean, {vuln_count} vulnerable, {err_count} error)', flush=True)
    print(
        f'CVEs    : CRITICAL={sev["CRITICAL"]}, HIGH={sev["HIGH"]}, MEDIUM={sev["MEDIUM"]}, '
        f'LOW={sev["LOW"]}, KEV={result["kev_count"]}, Excluded={result["excluded_cves_count"]}',
        flush=True,
    )
    for item in result['cves']:
        fw_list = ', '.join(format_target_name(name) for name in item['targets'])
        print(
            f'  - {item["cve_id"]} ({item["severity"]}, {item["score"] or "-"}) '
            f'{item["pkg_name"]}@{item["pkg_version"]} [{fw_list}]',
            flush=True,
        )
    print('=========================================\n', flush=True)


def send_wecom_webhook(webhook_url: str, markdown_content: str) -> bool:
    """POST a markdown message to a WeCom group bot webhook."""
    try:
        payload = json.dumps({
            'msgtype': 'markdown',
            'markdown': {
                'content': markdown_content,
            },
        }).encode('utf-8')

        req = urllib.request.Request(
            webhook_url,
            data=payload,
            headers={'Content-Type': 'application/json; charset=utf-8'},
            method='POST',
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            resp_body = resp.read().decode('utf-8', errors='replace')
            if resp.status != 200:
                log_error(f'WeCom webhook HTTP {resp.status}')
                return False
            resp_json = json.loads(resp_body)
            if resp_json.get('errcode') != 0:
                log_error(f'WeCom webhook API error: errcode={resp_json.get("errcode")}')
                return False
            log_info('WeCom webhook notification sent successfully.')
            return True
    except (
        urllib.error.URLError,
        http.client.HTTPException,
        ValueError,
        TimeoutError,
        json.JSONDecodeError,
        OSError,
    ) as exc:
        # Log only exception type to guarantee webhook URL/key can never leak into CI logs.
        log_error(f'Failed to send WeCom webhook notification ({type(exc).__name__})')
        return False


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description='Check ESP-AT SBOM files for CVEs, generate HTML reports, and notify via WeCom webhook.'
    )
    parser.add_argument(
        '--sbom-dir',
        default='sbom',
        help='Directory containing generated .spdx files (default: sbom)',
    )
    parser.add_argument(
        '--output-dir',
        default='sbom_reports',
        help='Directory to write HTML reports (default: sbom_reports)',
    )
    parser.add_argument(
        '--expected-targets',
        default='',
        help='Comma-separated list of expected firmware target names',
    )
    parser.add_argument(
        '--expected-targets-from-ci',
        action='store_true',
        help='Derive expected release firmware targets from .gitlab/ci/build.yml',
    )
    parser.add_argument(
        '--excluded-cves',
        default='tools/ci/excluded_cves.yaml',
        help='Path to local excluded_cves.yaml (default: tools/ci/excluded_cves.yaml)',
    )
    parser.add_argument(
        '--webhook-url',
        default=os.environ.get('AT_SBOM_WECOM_WEBHOOK_URL', ''),
        help='WeCom webhook URL (default: $AT_SBOM_WECOM_WEBHOOK_URL)',
    )
    parser.add_argument(
        '--no-local-db',
        action='store_true',
        help='Query NVD REST API directly instead of syncing local NVD mirror',
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    repo_root = pathlib.Path(__file__).resolve().parents[2]
    sbom_dir = pathlib.Path(args.sbom_dir)
    output_dir = pathlib.Path(args.output_dir)
    excluded_cves_path = pathlib.Path(args.excluded_cves)
    if not excluded_cves_path.is_absolute():
        excluded_cves_path = repo_root / excluded_cves_path

    expected_targets = [t.strip() for t in args.expected_targets.split(',') if t.strip()]
    if args.expected_targets_from_ci:
        try:
            ci_targets = derive_expected_targets_from_ci(repo_root)
        except (OSError, ValueError, yaml.YAMLError) as exc:
            log_error(f'Failed to derive expected targets from CI config: {exc}')
            return 1
        if not ci_targets:
            log_error('Derived zero expected targets from CI config.')
            return 1
        log_info(f'Derived {len(ci_targets)} expected release target(s) from CI config.')
        for t in ci_targets:
            if t not in expected_targets:
                expected_targets.append(t)

    warnings: List[str] = []
    try:
        excl_override, excl_fd, excl_tmp, excl_warn = prepare_excluded_cves(excluded_cves_path, output_dir)
        if excl_warn:
            warnings.append(excl_warn)
    except ValueError as exc:
        log_error(str(exc))
        return 1

    job_deadline = time.monotonic() + TOTAL_SCAN_BUDGET_S
    try:
        use_local_db = False
        if args.no_local_db:
            log_info('Using online NVD REST API (--no-local-db).')
        elif os.environ.get('NVDAPIKEY', '').strip():
            log_info('NVDAPIKEY detected; using online NVD REST API directly (skipping local NVD mirror clone).')
        else:
            if sync_local_nvd_db():
                use_local_db = True
            else:
                warn_msg = 'Local NVD mirror sync failed; fell back to online NVD REST API.'
                log_warn(warn_msg)
                warnings.append(warn_msg)

        idf_ref, idf_commit = read_idf_version_info(repo_root)
        result, per_target_data = aggregate_results(
            expected_targets,
            sbom_dir,
            use_local_db,
            excluded_cves_override=excl_override,
            pass_fd=excl_fd,
            deadline=job_deadline,
        )
    finally:
        if excl_fd is not None:
            os.close(excl_fd)
        if excl_tmp is not None and excl_tmp.exists():
            excl_tmp.unlink()

    index_path = sbom_html_report.write_html_reports(
        output_dir,
        result,
        per_target_data,
        idf_ref,
        idf_commit,
        format_target_name,
        warnings,
    )
    log_info(f'Wrote HTML reports to {output_dir} (entry: {index_path})')
    print_console_summary(result, idf_ref, idf_commit)

    wecom_md = build_wecom_markdown(result, idf_ref, idf_commit)
    webhook_url = args.webhook_url.strip()
    webhook_failed = False
    if webhook_url:
        if not send_wecom_webhook(webhook_url, wecom_md):
            webhook_failed = True
    else:
        log_warn('AT_SBOM_WECOM_WEBHOOK_URL is not set; skipping WeCom webhook notification.')

    failed_targets = [t for t in result['targets'] if t['status'] in ('MISSING', 'ERROR')]
    if not result['targets'] or failed_targets or result['cves'] or webhook_failed:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
