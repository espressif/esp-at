#!/usr/bin/env python3
#
# SPDX-FileCopyrightText: 2024-2026 Espressif Systems (Shanghai) CO LTD
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

import configparser
import csv
from dataclasses import dataclass
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from typing import Mapping, MutableMapping, Sequence

if sys.platform == 'win32':
    try:
        from colorama import init as colorama_init
    except ImportError:
        colorama_init = None
else:
    colorama_init = None


# =============================================================================
# Constants & Data Models
# =============================================================================

PROJECT_ROOT = Path(__file__).resolve().parent
FACTORY_PARAM_CSV = Path(
    'components', 'customized_partitions', 'raw_data', 'factory_param', 'factory_param_data.csv'
)
MODULE_INFO_REL_PATH = Path('build', 'module_info.json')

# Variables that may be inherited from EIM or another ESP-IDF shell and conflict with this project
CONFLICTING_IDF_ENV_VARS = (
    'IDF_PATH',
    'IDF_PYTHON_ENV_PATH',
    'ESP_IDF_VERSION',
    'IDF_DEACTIVATE_FILE_PATH',
    'OPENOCD_SCRIPTS',
    'ESP_ROM_ELF_DIR',
    'VIRTUAL_ENV',
    'PYTHONPATH',
    'PYTHONHOME',
)

CN_MIRROR_URL = 'https://git.espressif.com.cn/espressif'
CN_GITHUB_ASSETS = 'dl.espressif.cn/github_assets'

DEPRECATED_JIHULAB_ORIGINS = frozenset({
    'https://jihulab.com/esp-mirror/espressif/esp-at',
    'https://jihulab.com/esp-mirror/espressif/esp-at.git',
    'git@jihulab.com:esp-mirror/espressif/esp-at.git',
})
CN_MIRROR_ORIGINS = frozenset({
    'https://git.espressif.com.cn/espressif/esp-at',
    'https://git.espressif.com.cn/espressif/esp-at.git',
    'git@git.espressif.com.cn:espressif/esp-at.git',
    'ssh://git@git.espressif.com.cn/espressif/esp-at.git',
}) | DEPRECATED_JIHULAB_ORIGINS

LINUX_PREREQ_CMDS: dict[str, tuple[str, ...]] = {
    'apt-get': (
        'sudo', 'apt-get', 'install', 'git', 'wget', 'flex', 'bison', 'gperf',
        'python3', 'python3-pip', 'python3-venv', 'python3-setuptools', 'cmake',
        'ninja-build', 'ccache', 'libffi-dev', 'libssl-dev', 'dfu-util', 'libusb-1.0-0',
    ),
    'dnf': (
        'sudo', 'dnf', 'install', 'git', 'wget', 'flex', 'bison', 'gperf',
        'python3', 'python3-pip', 'python3-setuptools', 'cmake', 'ninja-build',
        'ccache', 'dfu-util', 'libusbx',
    ),
    'yum': (
        'sudo', 'yum', 'install', 'git', 'wget', 'flex', 'bison', 'gperf',
        'python3', 'python3-pip', 'python3-setuptools', 'cmake', 'ninja-build',
        'ccache', 'dfu-util', 'libusbx',
    ),
    'pacman': (
        'sudo', 'pacman', '-S', '--needed', 'gcc', 'git', 'make', 'flex', 'bison',
        'gperf', 'python', 'python-pip', 'python-setuptools', 'cmake', 'ninja',
        'ccache', 'dfu-util', 'libusb',
    ),
}
MACOS_PREREQ_CMD = ('brew', 'install', 'cmake', 'ninja', 'dfu-util', 'ccache', 'python3')

BUILD_SUBCOMMANDS = frozenset({'install', 'config', 'info'})
SHARED_VERBOSE_FLAGS = frozenset({'-v', '--verbose'})
BUILD_DIR_RED_FLAGS = ('CMakeLists.txt', '.git', '.svn')

Catalog = dict[str, dict[str, str]]  # {PLATFORM_*: {MODULE_NAME: description}}


class BuildError(Exception):
    """Fatal error raised by build.py."""


@dataclass(frozen=True)
class ProjectConfig:
    platform: str  # Canonical name with PLATFORM_ prefix, e.g. PLATFORM_ESP32C3
    module: str    # Uppercase module name, e.g. MINI-1
    silence: int   # 0 or 1
    description: str = ''

    @property
    def platform_short(self) -> str:
        return self.platform[len('PLATFORM_'):] if self.platform.startswith('PLATFORM_') else self.platform

    @property
    def target(self) -> str:
        return self.platform_short.lower()

    def to_dict(self) -> dict[str, object]:
        return {
            'platform': self.platform,
            'module': self.module,
            'description': self.description,
            'silence': self.silence,
        }


@dataclass(frozen=True)
class SubmoduleSpec:
    path: str
    repo: str
    ref: str
    ref_type: str  # 'branch' or 'tag'
    commit: str
    redirect: bool


@dataclass(frozen=True)
class CliOptions:
    command: str | None = None
    idf_args: tuple[str, ...] = ()
    platform: str | None = None
    module: str | None = None
    silence: int | None = None
    no_sync: bool = False
    verbose: bool = False
    show_help: bool = False
    show_idf_help: bool = False


# =============================================================================
# Logging & Subprocess Helpers
# =============================================================================

_VERBOSE = False


def log_info(msg: str) -> None:
    print(f'\033[32m{msg}\033[0m')


def log_warn(msg: str) -> None:
    print(f'\033[33m{msg}\033[0m')


def log_error(msg: str) -> None:
    print(f'\033[31m{msg}\033[0m', file=sys.stderr)


def log_debug(msg: str) -> None:
    if _VERBOSE:
        print(msg)


def _prog() -> str:
    return 'python build.py' if sys.platform == 'win32' else './build.py'


def run_cmd(
    cmd: Sequence[str],
    *,
    cwd: Path | None = None,
    env: Mapping[str, str] | None = None,
    error_msg: str | None = None,
) -> int:
    cmd_list = list(cmd)
    log_debug('Running command: ' + ' '.join(cmd_list))
    try:
        ret = subprocess.call(cmd_list, cwd=str(cwd) if cwd else None, env=env)
    except OSError as exc:
        if error_msg is not None:
            raise BuildError(f'{error_msg} ({exc})') from exc
        raise
    if ret != 0 and error_msg is not None:
        raise BuildError(error_msg)
    return ret


def capture_cmd(
    cmd: Sequence[str],
    *,
    cwd: Path | None = None,
    env: Mapping[str, str] | None = None,
    suppress_stderr: bool = False,
) -> str:
    cmd_list = list(cmd)
    log_debug('Capturing command: ' + ' '.join(cmd_list))
    stderr = subprocess.DEVNULL if suppress_stderr else None
    out = subprocess.check_output(cmd_list, cwd=str(cwd) if cwd else None, env=env, stderr=stderr)
    return out.decode('utf-8').strip()


# =============================================================================
# Project Configuration (factory_param_data.csv & build/module_info.json)
# =============================================================================

def normalize_platform_name(raw: str) -> str:
    name = raw.strip().upper()
    return f'PLATFORM_{name}' if name and not name.startswith('PLATFORM_') else name


def load_platform_catalog() -> Catalog:
    csv_path = PROJECT_ROOT / FACTORY_PARAM_CSV
    if not csv_path.is_file():
        raise BuildError(f'Factory parameter file does not exist: {csv_path}')

    with csv_path.open('r', encoding='utf-8', newline='') as f:
        numbered_rows = [
            (line_no, row)
            for line_no, row in enumerate(csv.reader(f), start=1)
            if row and row[0].strip() and not row[0].lstrip().startswith('#')
        ]
    if not numbered_rows:
        raise BuildError(f'Factory parameter file is empty: {csv_path}')

    headers = [col.strip() for col in numbered_rows[0][1]]
    col_idx: dict[str, int] = {}
    for col in ('platform', 'module_name', 'description'):
        if col not in headers:
            raise BuildError(f'Column "{col}" not found in {csv_path}')
        col_idx[col] = headers.index(col)

    catalog: Catalog = {}
    max_idx = max(col_idx.values())
    for line_no, row in numbered_rows[1:]:
        if len(row) <= max_idx:
            raise BuildError(f'Malformed CSV row {line_no} in {csv_path}')
        platform = normalize_platform_name(row[col_idx['platform']])
        module = row[col_idx['module_name']].strip().upper()
        desc = row[col_idx['description']].strip()
        catalog.setdefault(platform, {})[module] = desc

    if not catalog:
        raise BuildError(f'No platform definitions found in {csv_path}')
    return catalog


def load_project_config(catalog: Catalog) -> ProjectConfig | None:
    info_path = PROJECT_ROOT / MODULE_INFO_REL_PATH
    if not info_path.is_file():
        return None

    hint = f'"{info_path}" configuration error, please run "{_prog()} config" or delete it to reconfigure'
    try:
        with info_path.open('r', encoding='utf-8') as f:
            info = json.load(f)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BuildError(f'{hint} ({exc})') from exc

    if not isinstance(info, dict):
        raise BuildError(hint)

    platform = info.get('platform')
    module = info.get('module')
    silence = info.get('silence')
    # Downstream tools (e.g. mfg_nvs.py) match platform and module strings verbatim
    if (
        not isinstance(platform, str)
        or not isinstance(module, str)
        or isinstance(silence, bool)
        or silence not in (0, 1)
        or platform not in catalog
        or module not in catalog[platform]
    ):
        raise BuildError(hint)

    return ProjectConfig(platform, module, int(silence), catalog[platform][module])


def _clean_verified_build_dir() -> None:
    build_dir = PROJECT_ROOT / 'build'
    if not build_dir.exists() and not build_dir.is_symlink():
        return
    if build_dir.is_symlink():
        raise BuildError(
            f'Refusing to clean symlinked build directory "{build_dir}". '
            'Please clean it manually and re-run.'
        )
    if not build_dir.is_dir():
        return

    entries = [e for e in build_dir.iterdir() if e.name != MODULE_INFO_REL_PATH.name]
    if not entries:
        return

    for red_flag in BUILD_DIR_RED_FLAGS:
        if (build_dir / red_flag).exists():
            raise BuildError(
                f'Refusing to automatically clean "{build_dir}" because it contains "{red_flag}". '
                'Please clean it manually and re-run.'
            )

    cache_path = build_dir / 'CMakeCache.txt'
    if not cache_path.is_file():
        raise BuildError(
            f'Directory "{build_dir}" does not contain CMakeCache.txt; refusing to automatically '
            'delete files in it. Please clean it manually and re-run.'
        )

    home_dir = ''
    try:
        with cache_path.open('r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('CMAKE_HOME_DIRECTORY:'):
                    _, sep, val = line.partition('=')
                    if sep:
                        home_dir = val.strip()
                        break
    except (OSError, UnicodeDecodeError):
        pass

    if not home_dir or Path(home_dir).resolve() != PROJECT_ROOT.resolve():
        raise BuildError(
            f'Refusing to automatically clean "{build_dir}": cannot verify that CMakeCache.txt '
            f'belongs to "{PROJECT_ROOT}". Please clean it manually and re-run.'
        )

    for entry in entries:
        if entry.is_dir() and not entry.is_symlink():
            shutil.rmtree(entry)
        else:
            entry.unlink()

    log_warn(
        'Cleared stale build artifacts in build/ due to configuration change '
        '(preserved build/module_info.json).'
    )


def _backup_sdkconfig() -> None:
    sdkconfig = PROJECT_ROOT / 'sdkconfig'
    if not sdkconfig.exists():
        return
    backup = PROJECT_ROOT / 'sdkconfig.old'
    suffix = 1
    while backup.exists():
        backup = PROJECT_ROOT / f'sdkconfig.old.{suffix}'
        suffix += 1
    sdkconfig.replace(backup)
    log_warn(f'Moved existing sdkconfig to {backup.name} due to configuration change.')


def save_project_config(config: ProjectConfig, *, clean_build: bool = True) -> Path:
    if clean_build:
        _clean_verified_build_dir()

    info_path = PROJECT_ROOT / MODULE_INFO_REL_PATH
    info_path.parent.mkdir(parents=True, exist_ok=True)
    with info_path.open('w', encoding='utf-8') as f:
        json.dump(config.to_dict(), f)

    _backup_sdkconfig()
    return info_path


def _prompt_int(prompt: str, min_val: int, max_val: int) -> int:
    try:
        raw = input(prompt)
    except EOFError as exc:
        raise BuildError(
            'Interactive input unavailable; please specify --platform, --module, and --silence '
            f'with "{_prog()} config" or create build/module_info.json'
        ) from exc
    except KeyboardInterrupt as exc:
        raise BuildError('Configuration cancelled by user') from exc

    try:
        val = int(raw.strip())
    except ValueError as exc:
        raise BuildError(f'Invalid index: "{raw}"') from exc
    if val < min_val or val > max_val:
        raise BuildError(f'Invalid index: {val} (expected range [{min_val},{max_val}])')
    return val


def prompt_project_config(
    catalog: Catalog,
    *,
    platform: str | None = None,
    module: str | None = None,
    silence: int | None = None,
) -> ProjectConfig:
    platforms = list(catalog.keys())
    if platform is not None:
        chosen_platform = normalize_platform_name(platform)
        if chosen_platform not in catalog:
            valid = ', '.join(platforms)
            raise BuildError(f'Unsupported platform: "{platform}". Valid platforms: {valid}')
    else:
        print('Platform name:')
        for idx, name in enumerate(platforms, start=1):
            print(f'{idx}. {name}')
        chosen_platform = platforms[_prompt_int(f'choose(range[1,{len(platforms)}]):', 1, len(platforms)) - 1]

    modules = catalog[chosen_platform]
    module_names = list(modules.keys())
    if module is not None:
        chosen_module = module.strip().upper()
        if chosen_module not in modules:
            valid = ', '.join(module_names)
            raise BuildError(f'Unsupported module "{module}" for {chosen_platform}. Valid modules: {valid}')
    else:
        print('\nModule name:')
        for idx, name in enumerate(module_names, start=1):
            desc = modules[name]
            print(f'{idx}. {name}\t(Firmware description: {desc})' if desc else f'{idx}. {name}')
        chosen_module = module_names[_prompt_int(f'choose(range[1,{len(module_names)}]):', 1, len(module_names)) - 1]

    if silence is not None:
        if isinstance(silence, bool) or silence not in (0, 1):
            raise BuildError(f'Invalid silence value: {silence} (expected 0 or 1)')
        chosen_silence = int(silence)
    else:
        print('\nEnable silence mode to remove some logs and reduce the firmware size?')
        print('0. No')
        print('1. Yes')
        chosen_silence = _prompt_int('choose(range[0,1]):', 0, 1)

    return ProjectConfig(chosen_platform, chosen_module, chosen_silence, modules[chosen_module])


def resolve_project_config(catalog: Catalog, opts: CliOptions) -> ProjectConfig:
    has_overrides = any(v is not None for v in (opts.platform, opts.module, opts.silence))
    if opts.command != 'config' and not has_overrides:
        existing = load_project_config(catalog)
        if existing is not None:
            return existing

    config = prompt_project_config(
        catalog,
        platform=opts.platform,
        module=opts.module,
        silence=opts.silence,
    )
    save_project_config(config, clean_build=True)
    return config


# =============================================================================
# Git, Mirror & Submodule Sync
# =============================================================================

def get_at_origin() -> str:
    try:
        return capture_cmd(['git', 'remote', 'get-url', 'origin'], cwd=PROJECT_ROOT, suppress_stderr=True).rstrip('/')
    except (subprocess.CalledProcessError, OSError, UnicodeDecodeError):
        pass
    try:
        remotes = capture_cmd(['git', 'remote', '-v'], cwd=PROJECT_ROOT, suppress_stderr=True).split()
        return remotes[1].rstrip('/') if len(remotes) >= 2 else ''
    except (subprocess.CalledProcessError, OSError, UnicodeDecodeError):
        return ''


def get_doc_target() -> str:
    try:
        branch = capture_cmd(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], cwd=PROJECT_ROOT, suppress_stderr=True)
    except (subprocess.CalledProcessError, OSError, UnicodeDecodeError):
        return 'latest'
    return branch.replace('/', '-') if branch.startswith('release') else 'latest'


def resolve_module_config_dir(config: ProjectConfig) -> Path:
    module_dir = PROJECT_ROOT / 'module_config' / f'module_{config.module.lower()}'
    return module_dir if module_dir.exists() else PROJECT_ROOT / 'module_config' / f'module_{config.target}_default'


def parse_idf_version(idf_ver_file: Path) -> SubmoduleSpec:
    if not idf_ver_file.is_file():
        raise BuildError(f'File does not exist: {idf_ver_file}')

    fields: dict[str, str] = {}
    with idf_ver_file.open('r', encoding='utf-8') as f:
        for raw_line in f:
            line = raw_line.strip()
            if not line or line.startswith('#'):
                continue
            key, sep, val = line.partition(':')
            if sep and key.strip() in ('branch', 'tag', 'commit', 'repository'):
                fields[key.strip()] = val.strip()

    branch, tag = fields.get('branch', ''), fields.get('tag', '')
    commit, repo = fields.get('commit', ''), fields.get('repository', '')
    if branch and tag:
        raise BuildError(f'idf branch and tag cannot both be defined in {idf_ver_file}')
    if not branch and not tag:
        raise BuildError(f'idf branch or tag must be defined in {idf_ver_file}')
    if not commit:
        raise BuildError(f'idf commit is not defined in {idf_ver_file}')
    if not repo:
        raise BuildError(f'idf repository is not defined in {idf_ver_file}')

    return SubmoduleSpec(
        path='esp-idf',
        repo=repo,
        ref=branch or tag,
        ref_type='branch' if branch else 'tag',
        commit=commit,
        redirect=True,
    )


def parse_submodules(submodules_file: Path) -> tuple[list[SubmoduleSpec], list[str]]:
    if not submodules_file.is_file():
        return [], []

    cfg = configparser.ConfigParser()
    try:
        cfg.read(submodules_file, encoding='utf-8')
        specs: list[SubmoduleSpec] = []
        macros: list[str] = []
        for section in cfg.sections():
            parts = section.split(maxsplit=1)
            if len(parts) < 2:
                raise BuildError(f'Invalid submodule section header: "{section}"')
            name = parts[1].strip('"').strip("'").upper()
            macros.append(f'AT_{name}_SUPPORT')
            specs.append(SubmoduleSpec(
                path=cfg[section]['path'],
                repo=cfg[section]['url'],
                ref=cfg[section]['branch'],
                ref_type='branch',
                commit=cfg[section]['commit'],
                redirect=False,
            ))
    except (configparser.Error, OSError, UnicodeDecodeError, KeyError, IndexError) as exc:
        raise BuildError(f'Failed to parse submodules "{submodules_file}": {exc}') from exc
    return specs, macros


def _cleanup_stale_git_files(base_dir: Path) -> None:
    """Remove .git pointer files whose gitdir target no longer exists."""
    for root, _dirs, files in os.walk(base_dir):
        if '.git' not in files:
            continue
        git_file = Path(root) / '.git'
        try:
            content = git_file.read_text(encoding='utf-8').strip()
            if not content.startswith('gitdir:'):
                continue
            gitdir_str = content[len('gitdir:'):].strip()
            gitdir = Path(gitdir_str)
            if not gitdir.is_absolute():
                gitdir = Path(os.path.normpath(os.path.join(root, gitdir_str)))
            if not gitdir.is_dir():
                git_file.unlink()
        except (OSError, UnicodeDecodeError) as exc:
            log_debug(f'Ignored error inspecting {git_file}: {exc}')


def sync_submodule(spec: SubmoduleSpec, origin: str) -> None:
    sub_path = PROJECT_ROOT / spec.path
    repo = spec.repo

    if spec.redirect and origin in DEPRECATED_JIHULAB_ORIGINS:
        if sub_path.exists():
            repo_name = os.path.basename(repo)
            log_warn(
                'jihulab mirror is deprecated. Please update your remotes:\n'
                f'  git remote set-url origin {CN_MIRROR_URL}/esp-at.git\n'
                f'  git -C {spec.path} remote set-url origin {CN_MIRROR_URL}/{repo_name}'
            )
        else:
            log_warn(
                f'jihulab mirror is deprecated; redirecting to {CN_MIRROR_URL}. '
                f'Please update your remote: git remote set-url origin {CN_MIRROR_URL}/esp-at.git'
            )

    new_clone = False
    if not sub_path.exists():
        if spec.redirect and origin in CN_MIRROR_ORIGINS:
            print(f'Redirect repository to {CN_MIRROR_URL}')
            repo = f'{CN_MIRROR_URL}/{os.path.basename(repo)}'
        log_info(f'Cloning into submodule:"{spec.path}" from "{repo}" (This may take some time)..')
        run_cmd(['git', 'clone', '-b', spec.ref, repo, str(sub_path)], cwd=PROJECT_ROOT, error_msg='git clone failed')
        new_clone = True

    rev_parse_head = capture_cmd(['git', 'rev-parse', 'HEAD'], cwd=sub_path)
    need_update = False
    if rev_parse_head != spec.commit:
        need_update = True
        log_info(f'Synchronizing submodule:"{spec.path}" from "{repo}" (This may take some time)..')
        print(f'old commit: {rev_parse_head}')
        print(f'checkout commit: {spec.commit}')

        has_commit = subprocess.call(
            ['git', 'cat-file', '-e', f'{spec.commit}^{{commit}}'],
            cwd=str(sub_path),
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        ) == 0
        if not has_commit:
            print('expected commit not found, fetching tag or branch..')
            fetch_cmd = (
                ['git', 'fetch', 'origin', 'tag', spec.ref]
                if spec.ref_type == 'tag'
                else ['git', 'fetch', 'origin', spec.ref]
            )
            fetch_str = ' '.join(fetch_cmd)
            run_cmd(fetch_cmd, cwd=sub_path, error_msg=f'git fetch failed! Please manually run:\ncd {spec.path} && {fetch_str}')

        checkout_cmd = ['git', 'checkout', '-q', spec.commit, '--force']
        checkout_str = ' '.join(checkout_cmd)
        run_cmd(checkout_cmd, cwd=sub_path, error_msg=f'git checkout failed! Please manually run:\ncd {spec.path} && {checkout_str}')
    else:
        status_cmd = ['git', 'submodule', 'status'] if spec.path == 'esp-idf' else ['git', 'submodule', 'status', '--recursive']
        try:
            status_out = capture_cmd(status_cmd, cwd=sub_path, suppress_stderr=True)
            if any(line.lstrip().startswith('-') for line in status_out.splitlines()):
                need_update = True
        except (subprocess.CalledProcessError, OSError, UnicodeDecodeError):
            need_update = True

    if new_clone:
        run_cmd(['git', 'submodule', 'init'], cwd=sub_path, error_msg='git submodule init failed')

    if need_update or new_clone:
        sync_cmd = ['git', 'submodule', 'sync']
        run_cmd(sync_cmd, cwd=sub_path, error_msg=f'git submodule sync failed! Please manually run:\ncd {spec.path} && git submodule sync')
        # esp-idf only requires first-level submodules; nested submodules (e.g. cmock/openthread)
        # are unused and point directly to GitHub
        update_cmd = (
            ['git', 'submodule', 'update', '--init', '--force']
            if spec.path == 'esp-idf'
            else ['git', 'submodule', 'update', '--init', '--recursive', '--force']
        )
        if run_cmd(update_cmd, cwd=sub_path) != 0:
            log_warn('Submodule update failed, cleaning up stale gitdir references and retrying..')
            _cleanup_stale_git_files(sub_path)
            update_str = ' '.join(update_cmd)
            run_cmd(update_cmd, cwd=sub_path, error_msg=f'git submodule update failed! Please manually run:\ncd {spec.path} && {update_str}')

    use_commit = capture_cmd(['git', 'rev-parse', 'HEAD'], cwd=sub_path)
    log_info(f'Submodule "{spec.path}" is using commit: {use_commit}')


def _config_file(config_dir: Path, filename: str) -> Path:
    ext = os.environ.get('AT_EXT_MODULE_CFG')
    if ext and (Path(ext) / filename).exists():
        return Path(ext) / filename
    return config_dir / filename


def sync_all_submodules(config: ProjectConfig, origin: str, *, skip_sync: bool = False) -> list[str]:
    config_dir = resolve_module_config_dir(config)
    idf_spec = parse_idf_version(_config_file(config_dir, 'IDF_VERSION'))
    extra_specs, macros = parse_submodules(_config_file(config_dir, 'submodules'))

    if skip_sync:
        log_info('Skipping submodule synchronization (--no-sync).')
        return macros

    for spec in (idf_spec, *extra_specs):
        sync_submodule(spec, origin)
    log_info('submodules check completed for updates.')
    return macros


# =============================================================================
# Prerequisites & ESP-IDF Environment
# =============================================================================

def reset_conflicting_env_variables(env: MutableMapping[str, str] | None = None) -> None:
    """Clear conflicting ESP-IDF/Python env vars while preserving IDF_TOOLS_PATH."""
    target_env = os.environ if env is None else env
    for var in CONFLICTING_IDF_ENV_VARS:
        target_env.pop(var, None)


def get_idf_python(env: Mapping[str, str] | None = None) -> str | None:
    idf_py_dir = (os.environ if env is None else env).get('IDF_PYTHON_ENV_PATH')
    if not idf_py_dir:
        return None
    py_exe = Path(idf_py_dir) / ('Scripts/python.exe' if sys.platform == 'win32' else 'bin/python')
    return str(py_exe) if py_exe.exists() else None


def apply_idf_export_output(export_str: str, env: MutableMapping[str, str], *, platform: str = sys.platform) -> None:
    delimiter = ';' if platform == 'win32' else ':'
    for line in export_str.splitlines():
        if '=' not in line:
            continue
        key, value = line.split('=', 1)
        if key == 'PATH':
            current_path = env.get('PATH', '')
            if platform == 'win32' and '%PATH%' in value:
                value = value.replace('%PATH%', current_path)
            elif platform != 'win32' and '$PATH' in value:
                value = value.replace('$PATH', current_path)
            elif current_path:
                value = f'{value}{delimiter}{current_path}'
        env[key] = value


def setup_env_variables(*, from_install: bool = False, quiet: bool = False) -> str:
    if not quiet:
        log_info('Ready to set up environment variables..')
    log_debug(f'sys.platform is {sys.platform}')

    reset_conflicting_env_variables()
    idf_path = PROJECT_ROOT / 'esp-idf'
    os.environ['IDF_PATH'] = str(idf_path)
    if sys.platform == 'win32':
        os.environ.setdefault('PYTHONNOUSERSITE', 'True')

    install_cmd = f'{_prog()} install'
    idf_tools = idf_path / 'tools' / 'idf_tools.py'
    if not idf_tools.is_file():
        raise BuildError(f'ESP-IDF tools script not found at "{idf_tools}". Please run "{install_cmd}" first.')

    export_env = os.environ.copy()
    export_env['PYTHONIOENCODING'] = 'utf-8'
    export_env['PYTHONUTF8'] = '1'
    try:
        export_str = capture_cmd(
            [sys.executable, str(idf_tools), 'export', '--format=key-value'],
            cwd=PROJECT_ROOT,
            env=export_env,
            suppress_stderr=quiet and not _VERBOSE,
        )
    except (subprocess.CalledProcessError, OSError, UnicodeDecodeError) as exc:
        if from_install:
            raise BuildError(f'Failed to export ESP-IDF environment ({exc}); refusing to fall back to system Python') from exc
        raise BuildError(f'Failed to export ESP-IDF environment ({exc}). Please run "{install_cmd}" first.') from exc

    apply_idf_export_output(export_str, os.environ)
    env_path = os.environ.get('PATH')
    idf_py_dir = os.environ.get('IDF_PYTHON_ENV_PATH')
    log_debug(f'PATH is {env_path}')
    log_debug(f'IDF_PYTHON_ENV_PATH is {idf_py_dir}')

    py_exe = get_idf_python()
    if not py_exe:
        if from_install:
            raise BuildError('ESP-IDF python environment was not exported properly; refusing to install packages into system Python')
        raise BuildError(f'ESP-IDF python environment not found. Please run "{install_cmd}" first.')
    return py_exe


def install_compilation_env(target: str, origin: str) -> None:
    idf_path = PROJECT_ROOT / 'esp-idf'
    os.environ['IDF_PATH'] = str(idf_path)
    if sys.platform == 'win32':
        os.environ.setdefault('PYTHONNOUSERSITE', 'True')

    if origin in CN_MIRROR_ORIGINS and not os.environ.get('IDF_GITHUB_ASSETS'):
        os.environ['IDF_GITHUB_ASSETS'] = CN_GITHUB_ASSETS
        log_info(f'Using Espressif China mirror for IDF_GITHUB_ASSETS: {CN_GITHUB_ASSETS}')

    log_info('Ready to set up ESP-IDF tools..')
    idf_tools = str(idf_path / 'tools' / 'idf_tools.py')
    run_cmd([sys.executable, idf_tools, 'install-python-env'], cwd=PROJECT_ROOT, error_msg='set up ESP-IDF python-env failed')
    run_cmd([sys.executable, idf_tools, 'install', '--targets', target], cwd=PROJECT_ROOT, error_msg='set up ESP-IDF toolchains failed')

    py_exe = setup_env_variables(from_install=True)
    log_info('Ready to install ESP-AT python packages..')
    run_cmd([py_exe, '-m', 'pip', 'install', '-r', str(PROJECT_ROOT / 'requirements.txt')], cwd=PROJECT_ROOT, error_msg='install ESP-AT python packages failed!')
    print(f'\nAll done! You can now run:\n\n  {_prog()} build\n')


def detect_linux_package_manager(os_release_path: Path = Path('/etc/os-release')) -> str | None:
    os_id = id_like = ''
    try:
        with os_release_path.open('r', encoding='utf-8') as f:
            for line in f:
                if line.startswith('ID='):
                    os_id = line.split('=', 1)[1].strip().strip('"').lower()
                elif line.startswith('ID_LIKE='):
                    id_like = line.split('=', 1)[1].strip().strip('"').lower()
    except (OSError, UnicodeDecodeError):
        pass

    hint = f'{os_id} {id_like}'
    if any(name in hint for name in ('debian', 'ubuntu')):
        candidates: tuple[str, ...] = ('apt-get',)
    elif any(name in hint for name in ('fedora', 'rhel', 'centos', 'rocky', 'alma')):
        candidates = ('dnf', 'yum')
    elif 'arch' in hint:
        candidates = ('pacman',)
    else:
        candidates = ('apt-get', 'dnf', 'yum', 'pacman')

    return next((mgr for mgr in candidates if shutil.which(mgr)), None)


def install_prerequisites() -> None:
    log_info('Ready to install ESP-IDF prerequisites..')
    cmd: tuple[str, ...] | None = None
    if sys.platform == 'linux':
        pkg_mgr = detect_linux_package_manager()
        cmd = LINUX_PREREQ_CMDS.get(pkg_mgr) if pkg_mgr else None
        if not cmd:
            manual = '\n'.join('  - ' + ' '.join(v) for v in LINUX_PREREQ_CMDS.values())
            raise BuildError(f'unsupported Linux package manager. Please install ESP-IDF prerequisites manually:\n{manual}')
        log_info(f'Using package manager: {pkg_mgr}')
    elif sys.platform == 'darwin':
        cmd = MACOS_PREREQ_CMD
    elif sys.platform == 'win32':
        print(
            'Skipping OS package installation on Windows; please ensure Git and Python 3.11 '
            'or later are installed. build.py will set up ESP-IDF tools and Python environment.'
        )
    else:
        raise BuildError(f'unsupported platform: {sys.platform} till now.')

    if cmd and not os.environ.get('HAS_IDF_PREREQUISITES'):
        cmd_str = ' '.join(cmd)
        run_cmd(cmd, error_msg=f'install prerequisites failed! Please manually run:\n{cmd_str}')


# =============================================================================
# Patch & Build Execution
# =============================================================================

def apply_external_patches(chip: str, py_exe: str) -> None:
    ext = os.environ.get('AT_EXT_MODULE_CFG')
    if not ext:
        return
    patch_dir = Path(ext) / 'patch'
    patch_tool = PROJECT_ROOT / 'tools' / 'patch.py'
    if patch_dir.exists() and patch_tool.is_file():
        run_cmd([py_exe, str(patch_tool), str(patch_dir), chip, 'before_sdkconfig'], cwd=PROJECT_ROOT, error_msg='apply external patches failed.')
        log_info('external patches check completed for updates.')


def run_idf_py(config: ProjectConfig, macros: Sequence[str], idf_args: Sequence[str], py_exe: str) -> None:
    tool = PROJECT_ROOT / 'esp-idf' / 'tools' / 'idf.py'
    env = os.environ.copy()
    for macro in macros:
        env[macro] = macro
    env['ESP_AT_PROJECT_PLATFORM'] = config.platform
    env['ESP_AT_MODULE_NAME'] = config.module
    env['ESP_AT_PROJECT_PATH'] = str(PROJECT_ROOT)
    env['SILENCE'] = str(config.silence)

    run_cmd([py_exe, str(tool), f'-DIDF_TARGET={config.target}', *idf_args], cwd=PROJECT_ROOT, env=env, error_msg='idf.py build failed')

    flash_args = PROJECT_ROOT / 'build' / 'flash_project_args'
    if flash_args.is_file():
        data = flash_args.read_text(encoding='utf-8').splitlines()
        (PROJECT_ROOT / 'build' / 'download.config').write_text(' '.join(data), encoding='utf-8')


# =============================================================================
# CLI Parsing & Command Handlers
# =============================================================================

def format_help() -> str:
    prog = _prog()
    return (
        'Usage:\n'
        f'  {prog} install [config options] [--no-sync] [-v]\n'
        f'  {prog} config  [config options]\n'
        f'  {prog} info\n'
        f'  {prog} [--no-sync] [-v] <idf.py options/commands...>\n\n'
        'ESP-AT commands:\n'
        '  install              Install OS prerequisites, sync submodules, and set up ESP-IDF tools\n'
        '  config               Configure platform/module/silence in build/module_info.json\n'
        '  info                 Show current project configuration and ESP-IDF version status\n\n'
        'Common idf.py commands (forwarded directly):\n'
        '  build                Build the project\n'
        '  menuconfig           Run project configuration tool\n'
        '  flash                Flash the project (e.g. -p /dev/ttyUSB0 flash)\n'
        '  monitor              Display serial output\n'
        '  fullclean            Delete the entire build directory contents\n'
        '  size                 Print basic size information about the app\n\n'
        'Config options (for install / config):\n'
        '  --platform NAME      Set target platform (e.g. esp32c3)\n'
        '  --module NAME        Set module name (e.g. MINI-1)\n'
        '  --silence {0,1}      Set silence mode (0=disabled, 1=enabled)\n\n'
        'Options:\n'
        '  --no-sync            Skip git submodule check/sync\n'
        '  -v, --verbose        Enable verbose output for both build.py and idf.py\n'
        '  -h, --help           Show this help message\n'
        '  --help-idf           Show full idf.py help (requires ESP-IDF installed)\n\n'
        'Examples:\n'
        f'  {prog} install\n'
        f'  {prog} config --platform esp32c3 --module MINI-1 --silence 0\n'
        f'  {prog} build\n'
        f'  {prog} --no-sync -p /dev/ttyUSB0 flash monitor\n'
        f'  {prog} flash --help\n'
        f'  {prog} --help-idf\n'
    )


def _consume_option_value(argv: Sequence[str], index: int, opt: str, hint: str = '') -> tuple[str, int]:
    token = argv[index]
    suffix = f' {hint}' if hint else ''
    if '=' in token:
        val = token.split('=', 1)[1]
        if not val:
            raise BuildError(f'Option {opt} requires a value{suffix}')
        return val, index + 1
    if index + 1 >= len(argv) or argv[index + 1].startswith('-'):
        raise BuildError(f'Option {opt} requires a value{suffix}')
    return argv[index + 1], index + 2


def parse_cli_args(argv: Sequence[str]) -> CliOptions:
    command: str | None = None
    idf_args: list[str] = []
    shared_flags: list[str] = []
    platform: str | None = None
    module: str | None = None
    silence: int | None = None
    no_sync = verbose = show_help = show_idf_help = False

    i, n = 0, len(argv)
    while i < n:
        token = argv[i]
        if token == '--':
            if command is not None:
                raise BuildError(f'Unexpected "--" after "{command}" command')
            idf_args = list(argv[i + 1:])
            break
        if token in ('-h', '--help'):
            show_help = True
            i += 1
        elif token == '--help-idf':
            show_idf_help = True
            i += 1
        elif token == '--no-sync':
            no_sync = True
            i += 1
        elif token in SHARED_VERBOSE_FLAGS:
            verbose = True
            shared_flags.append(token)
            i += 1
        elif token == '--platform' or token.startswith('--platform='):
            platform, i = _consume_option_value(argv, i, '--platform')
        elif token == '--module' or token.startswith('--module='):
            module, i = _consume_option_value(argv, i, '--module')
        elif token == '--silence' or token.startswith('--silence='):
            raw, i = _consume_option_value(argv, i, '--silence', '(0 or 1)')
            if raw.strip() not in ('0', '1'):
                raise BuildError(f'Invalid --silence value "{raw}" (expected 0 or 1)')
            silence = int(raw.strip())
        elif command is None and token in BUILD_SUBCOMMANDS:
            command = token
            i += 1
        elif command is not None:
            raise BuildError(f'Unexpected argument "{token}" for "{command}" command')
        else:
            idf_args = list(argv[i:])
            break

    # Shared flags (-v/--verbose) apply to both build.py and idf.py
    if command is None and idf_args:
        if any(arg in SHARED_VERBOSE_FLAGS for arg in idf_args):
            verbose = True
        if shared_flags:
            idf_args = [*shared_flags, *idf_args]

    return CliOptions(command, tuple(idf_args), platform, module, silence, no_sync, verbose, show_help, show_idf_help)


def _idf_args_before_sep(idf_args: Sequence[str]) -> tuple[list[str], list[str]]:
    """Split idf_args at the first inner '--' separator."""
    try:
        sep = idf_args.index('--')
    except ValueError:
        return list(idf_args), []
    return list(idf_args[:sep]), list(idf_args[sep:])


def _is_idf_help_request(idf_args: Sequence[str]) -> bool:
    head, _ = _idf_args_before_sep(idf_args)
    return any(arg in ('-h', '--help') for arg in head)


def show_idf_help_if_available(idf_args: Sequence[str] = (), *, with_header: bool = False) -> int:
    idf_tool = PROJECT_ROOT / 'esp-idf' / 'tools' / 'idf.py'
    if not idf_tool.is_file():
        log_warn(f'ESP-IDF is not installed yet; run "{_prog()} install" first to view idf.py help.')
        return 1
    try:
        py_exe = setup_env_variables(quiet=True)
    except BuildError as exc:
        log_debug(str(exc))
        hint = '' if _VERBOSE else ' (re-run with -v for details)'
        log_warn(f'ESP-IDF Python environment is not ready; run "{_prog()} install" first to view idf.py help{hint}.')
        return 1

    head, tail = _idf_args_before_sep(idf_args)
    # Normalize -h to --help for compatibility with older ESP-IDF versions (e.g. v5.4.4)
    head = ['--help' if arg == '-h' else arg for arg in head]
    if '--help' not in head:
        head.append('--help')
    args = [*head, *tail]
    if with_header:
        print('\n--- idf.py --help ---\n', flush=True)
    return run_cmd([py_exe, str(idf_tool), *args], cwd=PROJECT_ROOT)


def handle_info_command(catalog: Catalog) -> None:
    config = load_project_config(catalog)
    if config is None:
        print(
            f'Project is not configured yet (missing {MODULE_INFO_REL_PATH}).\n'
            f'Run "{_prog()} config" or "{_prog()} install" to configure.'
        )
        return

    config_dir = resolve_module_config_dir(config)
    ext = os.environ.get('AT_EXT_MODULE_CFG')
    try:
        idf_spec = parse_idf_version(_config_file(config_dir, 'IDF_VERSION'))
        expected_idf = f'{idf_spec.ref} ({idf_spec.ref_type}) @ {idf_spec.commit}'
    except BuildError as exc:
        expected_idf = f'error ({exc})'

    idf_dir = PROJECT_ROOT / 'esp-idf'
    if not idf_dir.exists():
        current_idf = 'not cloned'
    else:
        current_idf = 'unknown (not a git repository)'
        try:
            toplevel = capture_cmd(['git', 'rev-parse', '--show-toplevel'], cwd=idf_dir, suppress_stderr=True)
            if Path(toplevel).resolve() == idf_dir.resolve():
                current_idf = capture_cmd(['git', 'rev-parse', 'HEAD'], cwd=idf_dir, suppress_stderr=True)
        except (subprocess.CalledProcessError, OSError, UnicodeDecodeError):
            pass

    print(f'Project root:    {PROJECT_ROOT}')
    print(f'Platform:        {config.platform} (target: {config.target})')
    print(f'Module:          {config.module}')
    if config.description:
        print(f'Description:     {config.description}')
    print(f'Silence mode:    {config.silence}')
    print(f'Module config:   {config_dir}')
    if ext:
        print(f'External config: {ext}')
    print(f'Expected IDF:    {expected_idf}')
    print(f'Current IDF:     {current_idf}')


def main(argv: Sequence[str] | None = None) -> int:
    global _VERBOSE
    if sys.platform == 'win32':
        if colorama_init is not None:
            colorama_init(autoreset=True)
        else:
            os.system('')

    opts = parse_cli_args(list(sys.argv[1:] if argv is None else argv))
    _VERBOSE = opts.verbose

    if opts.show_help:
        print(format_help(), end='', flush=True)
        if opts.show_idf_help and opts.command is None:
            return show_idf_help_if_available(opts.idf_args, with_header=True)
        return 0

    if opts.show_idf_help:
        if opts.command is not None:
            raise BuildError(f'--help-idf cannot be used with "{opts.command}" command')
        return show_idf_help_if_available(opts.idf_args)

    if opts.command is None and not opts.idf_args:
        doc_url = (
            f'https://docs.espressif.com/projects/esp-at/en/{get_doc_target()}/esp32/'
            'Compile_and_Develop/How_to_clone_project_and_compile_it.html'
        )
        log_error(f'Incorrect usage. Run "{_prog()} --help" for usage or refer to {doc_url}')
        return 2

    if any(v is not None for v in (opts.platform, opts.module, opts.silence)) and opts.command not in ('config', 'install'):
        raise BuildError('--platform, --module, and --silence can only be used with "config" or "install"')

    if opts.command is None and _is_idf_help_request(opts.idf_args):
        return show_idf_help_if_available(opts.idf_args)

    reset_conflicting_env_variables()
    catalog = load_platform_catalog()

    if opts.command == 'info':
        handle_info_command(catalog)
        return 0

    if opts.command == 'config':
        config = resolve_project_config(catalog, opts)
        log_info(f'Platform name:{config.platform_short}\tModule name:{config.module}\tSilence:{config.silence}')
        return 0

    if opts.command == 'install':
        install_prerequisites()

    config = resolve_project_config(catalog, opts)
    log_info(f'Platform name:{config.platform_short}\tModule name:{config.module}\tSilence:{config.silence}')

    origin = get_at_origin()
    macros = sync_all_submodules(config, origin, skip_sync=opts.no_sync)

    if opts.command == 'install':
        install_compilation_env(config.target, origin)
        return 0

    py_exe = setup_env_variables()
    apply_external_patches(config.target, py_exe)
    run_idf_py(config, macros, opts.idf_args, py_exe)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        log_error('Interrupted by user.')
        sys.exit(130)
    except Exception as exc:
        log_error(f'A fatal error occurred: {exc}')
        sys.exit(2)
