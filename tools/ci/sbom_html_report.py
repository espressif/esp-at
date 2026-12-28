# SPDX-FileCopyrightText: 2026 Espressif Systems (Shanghai) CO LTD
# SPDX-License-Identifier: Apache-2.0

"""Render self-contained, interactive HTML reports for ESP-AT SBOM vulnerability scans."""

import html
import os
import pathlib
from typing import Any, Callable, Dict, List

_CSS = '''
:root {
  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-alt: #f1f5f9;
  --border: #e2e8f0;
  --text: #0f172a;
  --text-muted: #475569;
  --text-light: #64748b;
  --pass: #059669;
  --pass-bg: #ecfdf5;
  --pass-bd: #a7f3d0;
  --warn: #d97706;
  --warn-bg: #fffbeb;
  --warn-bd: #fde68a;
  --crit: #dc2626;
  --crit-bg: #fef2f2;
  --crit-bd: #fecaca;
  --high: #ea580c;
  --high-bg: #fff7ed;
  --high-bd: #fed7aa;
  --med: #ca8a04;
  --med-bg: #fefce8;
  --med-bd: #fef08a;
  --low: #2563eb;
  --low-bg: #eff6ff;
  --low-bd: #bfdbfe;
  --excl: #6366f1;
  --excl-bg: #eef2ff;
  --excl-bd: #c7d2fe;
  --accent: #0f4c81;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  padding: 24px 20px 56px;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.55;
  font-size: 14px;
}
a { color: var(--accent); text-decoration: none; }
a:hover { text-decoration: underline; }
code {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  font-size: 12.5px;
  background: var(--surface-alt);
  padding: 2px 6px;
  border-radius: 5px;
  color: #1e293b;
}
.container { max-width: 1280px; margin: 0 auto; }
.breadcrumb { margin-bottom: 14px; font-size: 13px; color: var(--text-muted); }
.hero {
  background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
  color: #f8fafc;
  border-radius: 14px;
  padding: 24px 28px;
  margin-bottom: 20px;
  box-shadow: 0 4px 20px rgba(15, 23, 42, 0.08);
}
.hero-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}
.hero h1 { margin: 0; font-size: 22px; font-weight: 700; letter-spacing: -0.01em; }
.hero-sub { font-size: 13px; color: #cbd5e1; margin-top: 4px; }
.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-radius: 999px;
  font-weight: 700;
  font-size: 13px;
  letter-spacing: 0.02em;
}
.status-pass { background: rgba(16, 185, 129, 0.18); color: #6ee7b7; border: 1px solid rgba(16, 185, 129, 0.45); }
.status-warn { background: rgba(245, 158, 11, 0.2); color: #fcd34d; border: 1px solid rgba(245, 158, 11, 0.5); }
.status-err { background: rgba(239, 68, 68, 0.2); color: #fca5a5; border: 1px solid rgba(239, 68, 68, 0.5); }
.meta-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 10px 20px;
  font-size: 13px;
  color: #cbd5e1;
  border-top: 1px solid rgba(148, 163, 184, 0.22);
  padding-top: 14px;
}
.meta-grid strong { color: #f8fafc; font-weight: 600; }
.meta-grid a { color: #93c5fd; }
.meta-grid code { background: rgba(148, 163, 184, 0.18); color: #f1f5f9; }
.banner-warn {
  background: var(--warn-bg);
  border: 1px solid var(--warn-bd);
  color: #92400e;
  border-radius: 10px;
  padding: 12px 16px;
  margin-bottom: 18px;
  font-size: 13px;
}
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 14px;
  margin-bottom: 22px;
}
.kpi-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 16px 18px;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
}
.kpi-label {
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--text-light);
}
.kpi-value { font-size: 28px; font-weight: 700; margin: 4px 0 6px; line-height: 1.15; }
.kpi-detail { font-size: 12.5px; color: var(--text-muted); display: flex; flex-wrap: wrap; gap: 6px; }
.section {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  margin-bottom: 20px;
  box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
  overflow: hidden;
}
.section-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 15px 20px;
  border-bottom: 1px solid var(--border);
  background: #fbfdff;
}
.section-head h2 { margin: 0; font-size: 16px; font-weight: 700; }
.controls { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; }
.search-input {
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 6px 10px;
  font-size: 13px;
  min-width: 210px;
  outline: none;
}
.search-input:focus { border-color: var(--accent); box-shadow: 0 0 0 2px rgba(15, 76, 129, 0.12); }
.filter-btn {
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-muted);
  border-radius: 8px;
  padding: 5px 11px;
  font-size: 12.5px;
  font-weight: 600;
  cursor: pointer;
}
.filter-btn.active { background: var(--accent); color: #ffffff; border-color: var(--accent); }
.badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11.5px;
  font-weight: 700;
  line-height: 1.4;
  white-space: nowrap;
}
.b-critical { background: var(--crit-bg); color: var(--crit); border: 1px solid var(--crit-bd); }
.b-high { background: var(--high-bg); color: var(--high); border: 1px solid var(--high-bd); }
.b-medium { background: var(--med-bg); color: var(--med); border: 1px solid var(--med-bd); }
.b-low { background: var(--low-bg); color: var(--low); border: 1px solid var(--low-bd); }
.b-unknown, .b-none { background: var(--surface-alt); color: var(--text-muted); border: 1px solid var(--border); }
.b-pass { background: var(--pass-bg); color: var(--pass); border: 1px solid var(--pass-bd); }
.b-vulnerable { background: var(--high-bg); color: var(--high); border: 1px solid var(--high-bd); }
.b-missing, .b-error { background: var(--crit-bg); color: var(--crit); border: 1px solid var(--crit-bd); }
.b-excluded { background: var(--excl-bg); color: var(--excl); border: 1px solid var(--excl-bd); }
.b-kev { background: #7f1d1d; color: #ffffff; border: 1px solid #7f1d1d; }
.table-wrap { overflow-x: auto; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td {
  text-align: left;
  padding: 11px 14px;
  border-bottom: 1px solid var(--border);
  vertical-align: top;
}
th {
  background: var(--surface-alt);
  color: var(--text-muted);
  font-weight: 600;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.03em;
  white-space: nowrap;
}
tbody tr:hover { background: #f8fafc; }
tbody tr:last-child td { border-bottom: none; }
.num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
.cve-list { padding: 14px 20px; display: flex; flex-direction: column; gap: 12px; }
.cve-card {
  border: 1px solid var(--border);
  border-left: 4px solid var(--text-light);
  border-radius: 10px;
  padding: 14px 16px;
  background: #ffffff;
}
.cve-card.sev-critical { border-left-color: var(--crit); }
.cve-card.sev-high { border-left-color: var(--high); }
.cve-card.sev-medium { border-left-color: var(--med); }
.cve-card.sev-low { border-left-color: var(--low); }
.cve-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}
.cve-id { font-size: 15px; font-weight: 700; }
.cve-desc { color: var(--text-muted); font-size: 13px; margin: 6px 0 10px; }
.cve-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 18px;
  font-size: 12px;
  color: var(--text-light);
  margin-bottom: 8px;
}
.fw-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.fw-chip {
  display: inline-block;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 6px;
  background: var(--surface-alt);
  border: 1px solid var(--border);
  color: var(--text);
  font-weight: 500;
}
.fw-chip:hover { background: #e2e8f0; text-decoration: none; }
.empty-state { padding: 28px 20px; text-align: center; color: var(--pass); font-weight: 600; }
details.fold > summary {
  cursor: pointer;
  list-style: none;
  padding: 15px 20px;
  font-weight: 700;
  font-size: 15px;
  background: #fbfdff;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
details.fold > summary::-webkit-details-marker { display: none; }
details.fold[open] > summary { border-bottom: 1px solid var(--border); }
.footer-note {
  text-align: center;
  color: var(--text-light);
  font-size: 12px;
  margin-top: 24px;
}
'''

_INDEX_JS = '''
(function () {
  function setupFilter(containerId, itemSelector, searchId, btnGroupId) {
    var container = document.getElementById(containerId);
    if (!container) return;
    var search = document.getElementById(searchId);
    var group = document.getElementById(btnGroupId);
    var activeFilter = 'all';

    function apply() {
      var q = search ? search.value.trim().toLowerCase() : '';
      var items = container.querySelectorAll(itemSelector);
      for (var i = 0; i < items.length; i++) {
        var el = items[i];
        var fval = (el.getAttribute('data-filter') || '').toLowerCase();
        var text = (el.textContent || '').toLowerCase();
        var okFilter = activeFilter === 'all' || fval === activeFilter;
        var okSearch = !q || text.indexOf(q) !== -1;
        el.style.display = (okFilter && okSearch) ? '' : 'none';
      }
    }

    if (search) search.addEventListener('input', apply);
    if (group) {
      var btns = group.querySelectorAll('button[data-value]');
      for (var i = 0; i < btns.length; i++) {
        btns[i].addEventListener('click', function () {
          for (var j = 0; j < btns.length; j++) btns[j].classList.remove('active');
          this.classList.add('active');
          activeFilter = this.getAttribute('data-value') || 'all';
          apply();
        });
      }
    }
  }

  setupFilter('cve-list', '.cve-card', 'cve-search', 'cve-filters');
  setupFilter('target-tbody', 'tr', 'target-search', 'target-filters');
})();
'''


def _esc(value: Any) -> str:
    return html.escape('' if value is None else str(value), quote=True)


def _sev_badge(severity: str, score: str = '') -> str:
    sev = (severity or 'UNKNOWN').upper()
    cls = f'b-{sev.lower()}' if sev in ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'NONE', 'UNKNOWN') else 'b-unknown'
    label = f'{sev} {score}' if score else sev
    return f'<span class="badge {cls}">{_esc(label)}</span>'


def _status_badge(status: str) -> str:
    st = (status or 'UNKNOWN').upper()
    cls = f'b-{st.lower()}' if st in ('PASS', 'VULNERABLE', 'MISSING', 'ERROR') else 'b-unknown'
    return f'<span class="badge {cls}">{_esc(st)}</span>'


def _plural(count: int, singular: str, plural: str) -> str:
    return f'{count} {singular if count == 1 else plural}'


def get_commit_short_sha() -> str:
    """Return short commit SHA, preferring PIPELINE_COMMIT_SHA per .gitlab-ci.yml."""
    sha = (
        os.environ.get('PIPELINE_COMMIT_SHA')
        or os.environ.get('CI_COMMIT_SHORT_SHA')
        or os.environ.get('CI_COMMIT_SHA')
        or 'unknown'
    ).strip()
    return sha[:8] if sha != 'unknown' else 'unknown'


def dedupe_cve_records(records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Deduplicate CVE records by (cve_id, pkg_name, pkg_version) and merge CPE aliases."""
    merged: Dict[tuple, Dict[str, Any]] = {}
    ordered: List[Dict[str, Any]] = []
    for rec in records:
        key = (rec.get('cve_id', ''), rec.get('pkg_name', ''), rec.get('pkg_version', ''))
        if key not in merged:
            copy = dict(rec)
            merged[key] = copy
            ordered.append(copy)
            continue
        existing = merged[key]
        new_cpe = rec.get('cpe') or ''
        if new_cpe:
            cpes = [c.strip() for c in (existing.get('cpe') or '').split(',') if c.strip()]
            for cpe_item in [c.strip() for c in new_cpe.split(',') if c.strip()]:
                if cpe_item not in cpes:
                    cpes.append(cpe_item)
            existing['cpe'] = ', '.join(cpes)
    return ordered


def render_index_html(
    result: Dict[str, Any],
    idf_ref: str,
    idf_commit: str,
    format_target_name: Callable[[str], str],
    warnings: List[str],
) -> str:
    """Render the aggregated multi-firmware SBOM dashboard HTML."""
    branch = os.environ.get('CI_COMMIT_REF_NAME', 'local')
    commit = get_commit_short_sha()
    pipeline_url = os.environ.get('CI_PIPELINE_URL', '')

    targets = result['targets']
    cves = result['cves']
    excluded_list = result.get('excluded_cves', [])
    failed_targets = [t for t in targets if t['status'] in ('MISSING', 'ERROR')]
    pass_count = sum(1 for t in targets if t['status'] == 'PASS')
    vuln_count = sum(1 for t in targets if t['status'] == 'VULNERABLE')
    total_targets = len(targets)

    has_error = (total_targets == 0) or bool(failed_targets)
    if not has_error and not cves:
        pill_cls = 'status-pass'
        pill_text = 'PASS · 0 CVEs'
    elif has_error and not cves:
        pill_cls = 'status-err'
        pill_text = f'ERROR · {_plural(len(failed_targets), "Target Error", "Target Errors")}' if failed_targets else 'ERROR · No SBOM Files'
    else:
        parts = [_plural(len(cves), 'CVE', 'CVEs') + ' Found']
        if failed_targets:
            parts.append(_plural(len(failed_targets), 'Target Error', 'Target Errors'))
        pill_cls = 'status-warn'
        pill_text = 'WARNING · ' + ', '.join(parts)

    idf_display = f'{idf_ref} ({idf_commit})' if idf_commit else idf_ref
    sev = result['severity_counts']
    total_pkgs_sum = sum(t.get('packages_count', 0) for t in targets)
    scanned_pkgs_total = sum(t.get('cpe_packages_count', 0) for t in targets)
    skipped_pkgs_total = sum(t.get('skipped_packages_count', 0) for t in targets)
    ok_targets = sum(1 for t in targets if t['status'] in ('PASS', 'VULNERABLE'))
    avg_total = round(total_pkgs_sum / ok_targets) if ok_targets else 0
    avg_cpe = round(scanned_pkgs_total / ok_targets) if ok_targets else 0
    avg_skip = round(skipped_pkgs_total / ok_targets) if ok_targets else 0

    warning_banners = ''.join(
        f'<div class="banner-warn"><strong>Warning:</strong> {_esc(w)}</div>'
        for w in warnings
    )

    pipeline_meta = (
        f'<div><strong>Pipeline:</strong> <a href="{_esc(pipeline_url)}" target="_blank" rel="noopener">{_esc(pipeline_url)}</a></div>'
        if pipeline_url else ''
    )

    # Unexcluded CVEs section
    if not cves:
        cve_section_body = '<div class="empty-state">No unexcluded vulnerabilities were identified across scanned firmwares.</div>'
    else:
        cards: List[str] = []
        for item in cves:
            sev_lower = (item['severity'] or 'unknown').lower()
            kev_html = '<span class="badge b-kev">CISA KEV</span>' if item['kev'] else ''
            cvss_meta = ''
            if item.get('cvss_vector'):
                cvss_meta = f'<span><strong>CVSS { _esc(item.get("cvss_version", "")) }:</strong> <code>{_esc(item["cvss_vector"])}</code></span>'
            cpe_meta = f'<span><strong>CPE:</strong> <code>{_esc(item.get("cpe", ""))}</code></span>' if item.get('cpe') else ''
            desc_html = f'<div class="cve-desc">{_esc(item.get("description", ""))}</div>' if item.get('description') else ''
            chips = ''.join(
                f'<a class="fw-chip" href="{_esc(t)}.html">{_esc(format_target_name(t))}</a>'
                for t in item['targets']
            )
            cards.append(
                f'<div class="cve-card sev-{_esc(sev_lower)}" data-filter="{_esc(sev_lower)}">'
                f'<div class="cve-head">'
                f'<a class="cve-id" href="{_esc(item["link"])}" target="_blank" rel="noopener">{_esc(item["cve_id"])}</a>'
                f'{_sev_badge(item["severity"], item["score"])}'
                f'{kev_html}'
                f'<code>{_esc(item["pkg_name"])}@{_esc(item["pkg_version"])}</code>'
                f'<span style="margin-left:auto;font-size:12px;color:var(--text-light);">'
                f'{len(item["targets"])}/{total_targets} firmwares</span>'
                f'</div>'
                f'<div class="cve-meta">{cpe_meta}{cvss_meta}</div>'
                f'{desc_html}'
                f'<div class="fw-chips">{chips}</div>'
                f'</div>'
            )
        cve_section_body = f'<div class="cve-list" id="cve-list">{"".join(cards)}</div>'

    # Firmware target rows
    target_rows: List[str] = []
    for t in targets:
        fw_name = format_target_name(t['target'])
        st = t['status']
        filter_key = 'error' if st in ('MISSING', 'ERROR') else st.lower()
        if st in ('PASS', 'VULNERABLE'):
            report_cell = f'<a href="{_esc(t["target"])}.html">View Report &rarr;</a>'
        else:
            report_cell = f'<span style="color:var(--crit);">{_esc(t["error"])}</span>'
        target_rows.append(
            f'<tr data-filter="{_esc(filter_key)}">'
            f'<td><strong>{_esc(fw_name)}</strong></td>'
            f'<td><code>{_esc(t["target"])}</code></td>'
            f'<td>{_status_badge(st)}</td>'
            f'<td class="num">{t["packages_count"]}</td>'
            f'<td class="num">{t.get("cpe_packages_count", 0)}</td>'
            f'<td class="num">{t.get("skipped_packages_count", 0)}</td>'
            f'<td class="num"><strong>{t["cve_count"]}</strong></td>'
            f'<td class="num">{t["excluded_count"]}</td>'
            f'<td>{report_cell}</td>'
            f'</tr>'
        )

    # Excluded CVEs table
    excl_rows: List[str] = []
    for ex in excluded_list:
        excl_rows.append(
            f'<tr>'
            f'<td><a href="{_esc(ex["link"])}" target="_blank" rel="noopener"><strong>{_esc(ex["cve_id"])}</strong></a></td>'
            f'<td>{_sev_badge(ex["severity"], ex["score"])}</td>'
            f'<td><code>{_esc(ex["pkg_name"])}@{_esc(ex["pkg_version"])}</code></td>'
            f'<td>{_esc(ex.get("reason") or "-")}</td>'
            f'<td><code>{_esc(ex.get("vex_justification") or "-")}</code></td>'
            f'</tr>'
        )
    excl_table = (
        '<div class="table-wrap"><table>'
        '<thead><tr><th>CVE ID</th><th>Severity</th><th>Package</th><th>Exclusion Reason</th><th>VEX Justification</th></tr></thead>'
        f'<tbody>{"".join(excl_rows)}</tbody></table></div>'
        if excl_rows else '<div class="empty-state" style="color:var(--text-muted);">No excluded CVEs.</div>'
    )

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ESP-AT SBOM Security Scan Summary</title>
<style>{_CSS}</style>
</head>
<body>
<div class="container">
  <div class="hero">
    <div class="hero-top">
      <div>
        <h1>ESP-AT SBOM Security Scan</h1>
        <div class="hero-sub">Software Bill of Materials &amp; NVD Vulnerability Report</div>
      </div>
      <span class="status-pill {pill_cls}">{_esc(pill_text)}</span>
    </div>
    <div class="meta-grid">
      <div><strong>Branch:</strong> <code>{_esc(branch)}</code> (<code>{_esc(commit)}</code>)</div>
      <div><strong>ESP-IDF:</strong> <code>{_esc(idf_display)}</code></div>
      <div><strong>Scanned At:</strong> {_esc(result["timestamp"])}</div>
      <div><strong>Tool:</strong> <code>esp-idf-sbom {_esc(result["tool_version"] or "unknown")}</code></div>
      <div><strong>Database:</strong> {_esc(result["database"] or "unknown")}</div>
      {pipeline_meta}
    </div>
  </div>

  {warning_banners}

  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Firmware Targets</div>
      <div class="kpi-value">{total_targets}</div>
      <div class="kpi-detail">
        <span class="badge b-pass">{pass_count} clean</span>
        <span class="badge b-vulnerable">{vuln_count} vulnerable</span>
        <span class="badge b-error">{len(failed_targets)} error</span>
      </div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Unexcluded CVEs</div>
      <div class="kpi-value" style="color:{'var(--high)' if cves else 'var(--pass)'};">{len(cves)}</div>
      <div class="kpi-detail">
        <span class="badge b-critical">CRIT {sev["CRITICAL"]}</span>
        <span class="badge b-high">HIGH {sev["HIGH"]}</span>
        <span class="badge b-medium">MED {sev["MEDIUM"]}</span>
        <span class="badge b-low">LOW {sev["LOW"]}</span>
        <span class="badge b-kev">KEV {result["kev_count"]}</span>
      </div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Excluded CVEs</div>
      <div class="kpi-value" style="color:var(--excl);">{result["excluded_cves_count"]}</div>
      <div class="kpi-detail">Suppressed by upstream / component / local VEX</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Avg Packages / Firmware</div>
      <div class="kpi-value">{avg_total}</div>
      <div class="kpi-detail">
        <span><strong>{avg_cpe}</strong> matched by CPE</span>
        <span>&middot;</span>
        <span><strong>{avg_skip}</strong> no CPE</span>
      </div>
    </div>
  </div>

  <div class="section">
    <div class="section-head">
      <h2>Identified Unexcluded Vulnerabilities ({len(cves)})</h2>
      <div class="controls">
        <input id="cve-search" class="search-input" type="search" placeholder="Filter CVE, package, firmware...">
        <div id="cve-filters" class="controls">
          <button class="filter-btn active" data-value="all">All</button>
          <button class="filter-btn" data-value="critical">Critical</button>
          <button class="filter-btn" data-value="high">High</button>
          <button class="filter-btn" data-value="medium">Medium</button>
          <button class="filter-btn" data-value="low">Low</button>
        </div>
      </div>
    </div>
    {cve_section_body}
  </div>

  <div class="section">
    <div class="section-head">
      <h2>Firmware Targets ({total_targets})</h2>
      <div class="controls">
        <input id="target-search" class="search-input" type="search" placeholder="Filter firmware or job...">
        <div id="target-filters" class="controls">
          <button class="filter-btn active" data-value="all">All</button>
          <button class="filter-btn" data-value="vulnerable">Vulnerable</button>
          <button class="filter-btn" data-value="pass">Clean</button>
          <button class="filter-btn" data-value="error">Error</button>
        </div>
      </div>
    </div>
    <div class="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Firmware</th>
            <th>CI Job</th>
            <th>Status</th>
            <th class="num">Total Pkgs</th>
            <th class="num">CPE Matched</th>
            <th class="num">No CPE</th>
            <th class="num">CVEs</th>
            <th class="num">Excluded</th>
            <th>Details</th>
          </tr>
        </thead>
        <tbody id="target-tbody">{"".join(target_rows)}</tbody>
      </table>
    </div>
  </div>

  <div class="section">
    <details class="fold">
      <summary>
        <span>Excluded CVEs ({len(excluded_list)})</span>
        <span style="font-size:12px;color:var(--text-light);font-weight:500;">Click to expand</span>
      </summary>
      {excl_table}
    </details>
  </div>

  <div class="footer-note">
    Generated by <code>tools/ci/sbom_check.py</code> using <code>esp-idf-sbom</code> &middot; Click any firmware row or chip for full component-level details.
  </div>
</div>
<script>{_INDEX_JS}</script>
</body>
</html>
'''


def render_target_html(
    target: str,
    fw_name: str,
    data: Dict[str, Any],
    idf_ref: str,
    idf_commit: str,
) -> str:
    """Render a detailed per-firmware HTML report from esp-idf-sbom JSON output."""
    records = data.get('records', [])
    vuln_records = dedupe_cve_records([r for r in records if r.get('vulnerable') == 'YES'])
    excl_records = dedupe_cve_records([r for r in records if r.get('vulnerable') == 'EXCLUDED'])
    clean_records = [r for r in records if r.get('vulnerable') == 'NO']
    skipped_records = [r for r in records if r.get('vulnerable') == 'SKIPPED']

    pkgs_total = data.get('cves_summary', {}).get('packages_count', 0)
    cpe_pkgs = len({
        r.get('pkg_name', '')
        for r in records
        if r.get('vulnerable') in ('YES', 'MAYBE', 'EXCLUDED', 'NO')
    })
    skipped_pkgs = len({r.get('pkg_name', '') for r in skipped_records})

    pill_cls = 'status-warn' if vuln_records else 'status-pass'
    pill_text = f'VULNERABLE · {_plural(len(vuln_records), "CVE", "CVEs")}' if vuln_records else 'PASS · 0 CVEs'
    idf_display = f'{idf_ref} ({idf_commit})' if idf_commit else idf_ref

    # Vulnerable cards
    if not vuln_records:
        vuln_body = '<div class="empty-state">No unexcluded vulnerabilities found in this firmware.</div>'
    else:
        cards: List[str] = []
        for r in vuln_records:
            sev = (r.get('cvss_base_severity') or 'UNKNOWN').upper()
            score = r.get('cvss_base_score') or ''
            cve_id = r.get('cve_id') or ''
            link = r.get('cve_link') or f'https://nvd.nist.gov/vuln/detail/{cve_id}'
            kev_html = '<span class="badge b-kev">CISA KEV</span>' if r.get('kev_added') else ''
            cvss_vec = r.get('cvss_vector_string') or ''
            cvss_ver = r.get('cvss_version') or ''
            cards.append(
                f'<div class="cve-card sev-{_esc(sev.lower())}">'
                f'<div class="cve-head">'
                f'<a class="cve-id" href="{_esc(link)}" target="_blank" rel="noopener">{_esc(cve_id)}</a>'
                f'{_sev_badge(sev, score)}'
                f'{kev_html}'
                f'<code>{_esc(r.get("pkg_name", ""))}@{_esc(r.get("pkg_version", ""))}</code>'
                f'</div>'
                f'<div class="cve-meta">'
                f'<span><strong>CPE:</strong> <code>{_esc(r.get("cpe", "-"))}</code></span>'
                f'<span><strong>CVSS {_esc(cvss_ver)}:</strong> <code>{_esc(cvss_vec or "-")}</code></span>'
                f'<span><strong>Status:</strong> {_esc(r.get("status", "-"))}</span>'
                f'</div>'
                f'<div class="cve-desc">{_esc(r.get("cve_desc", ""))}</div>'
                f'</div>'
            )
        vuln_body = f'<div class="cve-list">{"".join(cards)}</div>'

    # Excluded table
    excl_rows = [
        f'<tr>'
        f'<td><a href="{_esc(r.get("cve_link") or "")}" target="_blank" rel="noopener"><strong>{_esc(r.get("cve_id", ""))}</strong></a></td>'
        f'<td>{_sev_badge(r.get("cvss_base_severity") or "UNKNOWN", r.get("cvss_base_score") or "")}</td>'
        f'<td><code>{_esc(r.get("pkg_name", ""))}@{_esc(r.get("pkg_version", ""))}</code></td>'
        f'<td>{_esc(r.get("exclude_reason") or "-")}</td>'
        f'<td><code>{_esc(r.get("vex_justification") or "-")}</code></td>'
        f'</tr>'
        for r in excl_records
    ]
    excl_body = (
        '<div class="table-wrap"><table>'
        '<thead><tr><th>CVE ID</th><th>Severity</th><th>Package</th><th>Reason</th><th>VEX Justification</th></tr></thead>'
        f'<tbody>{"".join(excl_rows)}</tbody></table></div>'
        if excl_rows else '<div class="empty-state" style="color:var(--text-muted);">No excluded CVEs.</div>'
    )

    # Clean packages table
    clean_rows = [
        f'<tr>'
        f'<td><strong>{_esc(r.get("pkg_name", ""))}</strong></td>'
        f'<td><code>{_esc(r.get("pkg_version", ""))}</code></td>'
        f'<td><code>{_esc(r.get("cpe", "-"))}</code></td>'
        f'</tr>'
        for r in clean_records
    ]
    clean_body = (
        '<div class="table-wrap"><table>'
        '<thead><tr><th>Package</th><th>Version</th><th>CPE</th></tr></thead>'
        f'<tbody>{"".join(clean_rows)}</tbody></table></div>'
        if clean_rows else '<div class="empty-state" style="color:var(--text-muted);">No clean CPE-matched packages.</div>'
    )

    # Skipped (no CPE) packages table
    skipped_rows = [
        f'<tr>'
        f'<td><code>{_esc(r.get("pkg_name", ""))}</code></td>'
        f'<td><code>{_esc(r.get("pkg_version", ""))}</code></td>'
        f'</tr>'
        for r in skipped_records
    ]
    skipped_body = (
        '<div class="table-wrap"><table>'
        '<thead><tr><th>Package</th><th>Version</th></tr></thead>'
        f'<tbody>{"".join(skipped_rows)}</tbody></table></div>'
        if skipped_rows else '<div class="empty-state" style="color:var(--text-muted);">None.</div>'
    )

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(fw_name)} - ESP-AT SBOM Report</title>
<style>{_CSS}</style>
</head>
<body>
<div class="container">
  <div class="breadcrumb"><a href="index.html">&larr; Back to ESP-AT SBOM Summary</a></div>
  <div class="hero">
    <div class="hero-top">
      <div>
        <h1>{_esc(fw_name)}</h1>
        <div class="hero-sub">CI Job: <code>{_esc(target)}</code> &middot; SBOM: <code>{_esc(target)}.spdx</code></div>
      </div>
      <span class="status-pill {pill_cls}">{_esc(pill_text)}</span>
    </div>
    <div class="meta-grid">
      <div><strong>ESP-IDF:</strong> <code>{_esc(idf_display)}</code></div>
      <div><strong>Report Date:</strong> {_esc(data.get("date", ""))}</div>
      <div><strong>Tool:</strong> <code>esp-idf-sbom {_esc((data.get("tool") or {}).get("version", ""))}</code></div>
      <div><strong>Database:</strong> {_esc(data.get("database", ""))}</div>
    </div>
  </div>

  <div class="kpi-grid">
    <div class="kpi-card">
      <div class="kpi-label">Unexcluded CVEs</div>
      <div class="kpi-value" style="color:{'var(--high)' if vuln_records else 'var(--pass)'};">{len(vuln_records)}</div>
      <div class="kpi-detail">Requires assessment or upgrade</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Excluded CVEs</div>
      <div class="kpi-value" style="color:var(--excl);">{len(excl_records)}</div>
      <div class="kpi-detail">Suppressed by VEX / exclusion list</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">CPE-Matched Packages</div>
      <div class="kpi-value" style="color:var(--pass);">{cpe_pkgs}</div>
      <div class="kpi-detail">Checked against NVD out of {pkgs_total} total</div>
    </div>
    <div class="kpi-card">
      <div class="kpi-label">Packages Without CPE</div>
      <div class="kpi-value" style="color:var(--text-light);">{skipped_pkgs}</div>
      <div class="kpi-detail">Internal / no-CPE components</div>
    </div>
  </div>

  <div class="section">
    <div class="section-head">
      <h2>Identified Vulnerabilities ({len(vuln_records)})</h2>
    </div>
    {vuln_body}
  </div>

  <div class="section">
    <details class="fold" {'open' if excl_records else ''}>
      <summary>
        <span>Excluded Vulnerabilities ({len(excl_records)})</span>
        <span style="font-size:12px;color:var(--text-light);font-weight:500;">Click to toggle</span>
      </summary>
      {excl_body}
    </details>
  </div>

  <div class="section">
    <details class="fold" open>
      <summary>
        <span>Clean Packages Checked Against NVD ({len(clean_records)})</span>
        <span style="font-size:12px;color:var(--text-light);font-weight:500;">Click to toggle</span>
      </summary>
      {clean_body}
    </details>
  </div>

  <div class="section">
    <details class="fold">
      <summary>
        <span>Packages Without CPE Information ({len(skipped_records)})</span>
        <span style="font-size:12px;color:var(--text-light);font-weight:500;">Click to toggle</span>
      </summary>
      {skipped_body}
    </details>
  </div>

  <div class="footer-note">
    <a href="index.html">&larr; Back to ESP-AT SBOM Summary</a>
  </div>
</div>
</body>
</html>
'''


def write_html_reports(
    output_dir: pathlib.Path,
    result: Dict[str, Any],
    per_target_data: Dict[str, Dict[str, Any]],
    idf_ref: str,
    idf_commit: str,
    format_target_name: Callable[[str], str],
    warnings: List[str],
) -> pathlib.Path:
    """Write index.html and one <target>.html per successfully scanned firmware."""
    output_dir.mkdir(parents=True, exist_ok=True)
    for target, data in per_target_data.items():
        fw_name = format_target_name(target)
        target_html = render_target_html(target, fw_name, data, idf_ref, idf_commit)
        (output_dir / f'{target}.html').write_text(target_html, encoding='utf-8')

    index_path = output_dir / 'index.html'
    index_html = render_index_html(result, idf_ref, idf_commit, format_target_name, warnings)
    index_path.write_text(index_html, encoding='utf-8')
    return index_path
