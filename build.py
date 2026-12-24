#!/usr/bin/env python3
#
# SPDX-FileCopyrightText: 2024-2026 Espressif Systems (Shanghai) CO LTD
# SPDX-License-Identifier: Apache-2.0

import os
import sys
import subprocess
import json
import shutil

# color output on windows
if sys.platform == 'win32':
    try:
        from colorama import init as colorama_init
    except ImportError:
        colorama_init = None

# preset environment variables
if sys.platform == 'win32':
    sys_delimiter = ';'
else:
    sys_delimiter = ':'

at_targets = ['esp32', 'esp32c2', 'esp32c3', 'esp32c5', 'esp32c6', 'esp32c61', 'esp32s2']
at_macro_pairs = []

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

def ESP_LOGI(x):
    print(f'\033[32m{x}\033[0m')

def ESP_LOGW(x):
    print(f'\033[33m{x}\033[0m')

def ESP_LOGE(x):
    print(f'\033[31m{x}\033[0m')

def cn_mirror_repo_preprocess():
    print('Redirect repository to https://git.espressif.com.cn/espressif')
    return 'https://git.espressif.com.cn/espressif'

def cn_mirror_repo_postprocess(path, redirect_repo):
    pass

DEPRECATED_JIHULAB_ORIGINS = {
    'https://jihulab.com/esp-mirror/espressif/esp-at',
    'https://jihulab.com/esp-mirror/espressif/esp-at.git',
    'git@jihulab.com:esp-mirror/espressif/esp-at.git',
}

preset_origins = {
    'https://git.espressif.com.cn/espressif/esp-at': {'preprocess': cn_mirror_repo_preprocess, 'postprocess': cn_mirror_repo_postprocess},
    'https://git.espressif.com.cn/espressif/esp-at.git': {'preprocess': cn_mirror_repo_preprocess, 'postprocess': cn_mirror_repo_postprocess},
    'git@git.espressif.com.cn:espressif/esp-at.git': {'preprocess': cn_mirror_repo_preprocess, 'postprocess': cn_mirror_repo_postprocess},
    'ssh://git@git.espressif.com.cn/espressif/esp-at.git': {'preprocess': cn_mirror_repo_preprocess, 'postprocess': cn_mirror_repo_postprocess},
    'https://jihulab.com/esp-mirror/espressif/esp-at': {'preprocess': cn_mirror_repo_preprocess, 'postprocess': cn_mirror_repo_postprocess},
    'https://jihulab.com/esp-mirror/espressif/esp-at.git': {'preprocess': cn_mirror_repo_preprocess, 'postprocess': cn_mirror_repo_postprocess},
    'git@jihulab.com:esp-mirror/espressif/esp-at.git': {'preprocess': cn_mirror_repo_preprocess, 'postprocess': cn_mirror_repo_postprocess},
}

def get_at_origin():
    try:
        return subprocess.check_output(
            ['git', 'remote', 'get-url', 'origin'],
            stderr=subprocess.DEVNULL,
        ).decode(encoding='utf-8').strip().rstrip('/')
    except subprocess.CalledProcessError:
        remotes = subprocess.check_output(['git', 'remote', '-v']).decode(encoding='utf-8').split()
        return remotes[1].rstrip('/') if len(remotes) >= 2 else ''

def at_sync_submodule(path, repo, ref, ref_type, commit, redirect):
    at_origin = get_at_origin()

    if redirect == 1 and at_origin in DEPRECATED_JIHULAB_ORIGINS:
        if os.path.exists(path):
            repo_name = os.path.basename(repo)
            ESP_LOGW(
                f'jihulab mirror is deprecated. Please update your remotes:\n'
                f'  git remote set-url origin https://git.espressif.com.cn/espressif/esp-at.git\n'
                f'  git -C {path} remote set-url origin https://git.espressif.com.cn/espressif/{repo_name}'
            )
        else:
            ESP_LOGW(
                'jihulab mirror is deprecated; redirecting to https://git.espressif.com.cn/espressif. '
                'Please update your remote: git remote set-url origin https://git.espressif.com.cn/espressif/esp-at.git'
            )

    new_clone = False
    if not os.path.exists(path):
        # clone repository
        if at_origin in preset_origins:
            if redirect == 1:
                repo = '/'.join([preset_origins[at_origin]['preprocess'](), os.path.basename(repo)])

        ESP_LOGI(f'Cloning into submodule:"{path}" from "{repo}" (This may take some time)..')
        ret = subprocess.call(['git', 'clone', '-b', ref, repo, path])
        if ret:
            raise Exception('git clone failed')
        new_clone = True

    rev_parse_head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=path).decode(encoding='utf-8').strip()
    need_update = False
    if rev_parse_head != commit:
        need_update = True
        ESP_LOGI(f'Synchronizing submodule:"{path}" from "{repo}" (This may take time)..')
        print(f'old commit: {rev_parse_head}')
        print(f'checkout commit: {commit}')
        # fetch tag or branch only if commit not found
        ret = subprocess.call(['git', 'log', '-1', commit], cwd=path)
        if ret:
            print('expected commit not found, fetching tag or branch..')
            if ref_type == 'tag':
                fetch_cmd = ['git', 'fetch', 'origin', 'tag', ref]
            else:
                fetch_cmd = ['git', 'fetch', 'origin', ref]
            ret = subprocess.call(fetch_cmd, cwd=path)
            if ret:
                cmd_str = ' '.join(fetch_cmd)
                raise Exception(f'git fetch failed! Please manually run:\r\ncd {path} && {cmd_str}')
        checkout_cmd = ['git', 'checkout', '-q', commit, '--force']
        ret = subprocess.call(checkout_cmd, cwd=path)
        if ret:
            cmd_str = ' '.join(checkout_cmd)
            raise Exception(f'git checkout failed! Please manually run:\r\ncd {path} && {cmd_str}')
    else:
        # check if submodules are properly initialized even when commit matches
        try:
            status_cmd = ['git', 'submodule', 'status'] if path == 'esp-idf' else ['git', 'submodule', 'status', '--recursive']
            status_output = subprocess.check_output(
                status_cmd,
                cwd=path,
                stderr=subprocess.DEVNULL,
            ).decode(encoding='utf-8')
            if any(line.lstrip().startswith('-') for line in status_output.splitlines()):
                need_update = True
        except subprocess.CalledProcessError:
            need_update = True

    if new_clone:
        # init submodules for cloned repository
        ret = subprocess.call(['git', 'submodule', 'init'], cwd=path)
        if ret:
            raise Exception('git submodule init failed')

        if at_origin in preset_origins:
            # redirect esp-idf submodules if esp-idf itself is redirected (just redirect one-level submodules currently)
            if redirect and path == 'esp-idf':
                preset_origins[at_origin]['postprocess'](path, None)

    if need_update or new_clone:
        sync_cmd = ['git', 'submodule', 'sync']
        ret = subprocess.call(sync_cmd, cwd=path)
        if ret:
            cmd_str = ' '.join(sync_cmd)
            raise Exception(f'git submodule sync failed! Please manually run:\r\ncd {path} && {cmd_str}')
        # esp-idf only requires first-level submodules; nested submodules (e.g. cmock/openthread) are unused and point directly to GitHub
        if path == 'esp-idf':
            update_cmd = ['git', 'submodule', 'update', '--init', '--force']
        else:
            update_cmd = ['git', 'submodule', 'update', '--init', '--recursive', '--force']
        ret = subprocess.call(update_cmd, cwd=path)
        if ret:
            ESP_LOGW('Submodule update failed, cleaning up stale gitdir references and retrying..')
            # find and remove .git files with broken gitdir references (not .git directories)
            for root, dirs, files in os.walk(path):
                if '.git' in files:
                    git_file = os.path.join(root, '.git')
                    try:
                        with open(git_file, 'r') as f:
                            content = f.read().strip()
                        if content.startswith('gitdir:'):
                            gitdir = content[len('gitdir:'):].strip()
                            if not os.path.isabs(gitdir):
                                gitdir = os.path.normpath(os.path.join(root, gitdir))
                            if not os.path.isdir(gitdir):
                                os.remove(git_file)
                    except Exception:
                        pass
            ret = subprocess.call(update_cmd, cwd=path)
            if ret:
                cmd_str = ' '.join(update_cmd)
                raise Exception(f'git submodule update failed! Please manually run:\r\ncd {path} && {cmd_str}')

    use_commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=path).decode(encoding='utf-8').strip()
    ESP_LOGI(f'Submodule "{path}" is using commit: {use_commit}')

def at_parse_idf_version(idf_ver_file, pairs):
    if not os.path.exists(idf_ver_file):
        ESP_LOGE(f'File does not exist: {idf_ver_file}')
        sys.exit(2)

    branch = ''
    tag = ''
    commit = ''
    repo = ''
    with open(idf_ver_file) as f:
        for line in f.readlines():
            index = line.strip().find('branch:')
            if index >= 0:
                branch = line[index + len('branch:'):].rstrip('\n')
                continue
            index = line.strip().find('tag:')
            if index >= 0:
                tag = line[index + len('tag:'):].rstrip('\n')
                continue
            index = line.strip().find('commit:')
            if index >= 0:
                commit = line[index + len('commit:'):].rstrip('\n')
                continue
            index = line.strip().find('repository:')
            if index >= 0:
                repo = line[index + len('repository:'):].rstrip('\n')
                continue

    if branch and tag:
        sys.exit('ERROR: idf branch and tag cannot both be defined')
    if not branch and not tag:
        sys.exit('ERROR: idf branch or tag must be defined')
    if len(commit) <= 0:
        sys.exit('ERROR: idf commit is not defined')
    if len(repo) <= 0:
        sys.exit('ERROR: idf url is not defined')

    if branch:
        pairs.append(('esp-idf', repo, branch, 'branch', commit, 1))
    else:
        pairs.append(('esp-idf', repo, tag, 'tag', commit, 1))

def at_parse_submodules(submodules_file, pairs):
    import configparser
    if not os.path.exists(submodules_file):
        return None
    config = configparser.ConfigParser()
    config.read(submodules_file)
    for item in config.sections():
        at_macro_pairs.append('AT_' + item.split()[1].strip('"').upper() + '_SUPPORT')
        pairs.append((config[item]['path'], config[item]['url'], config[item]['branch'], 'branch', config[item]['commit'], 0))

def at_submodules_update(platform, module):
    config_dir = os.path.join(os.getcwd(), 'module_config', f'module_{module.lower()}')
    if not os.path.exists(config_dir):
        config_dir = os.path.join(os.getcwd(), 'module_config', f'module_{platform.lower()}_default')

    pairs = []
    ext_module_cfg = os.environ.get('AT_EXT_MODULE_CFG')
    if ext_module_cfg and os.path.exists(os.path.join(ext_module_cfg, 'IDF_VERSION')):
        idf_ver_file = os.path.join(ext_module_cfg, 'IDF_VERSION')
    else:
        idf_ver_file = os.path.join(config_dir, 'IDF_VERSION')
    at_parse_idf_version(idf_ver_file, pairs)

    try:
        if ext_module_cfg and os.path.exists(os.path.join(ext_module_cfg, 'submodules')):
            submodules_file = os.path.join(ext_module_cfg, 'submodules')
        else:
            submodules_file = os.path.join(config_dir, 'submodules')
        at_parse_submodules(submodules_file, pairs)
    except Exception as e:
        ESP_LOGE(f'Failed to parse submodules:"{submodules_file}" ({e})')
        sys.exit(2)

    for path, repo, ref, ref_type, commit, redirect in list(filter(None, pairs)):
        at_sync_submodule(path, repo, ref, ref_type, commit, redirect)

    ESP_LOGI('submodules check completed for updates.')

def get_idf_python():
    idf_python_env_path = os.environ.get('IDF_PYTHON_ENV_PATH')
    if idf_python_env_path:
        if sys.platform == 'win32':
            py_exe = os.path.join(idf_python_env_path, 'Scripts', 'python.exe')
        else:
            py_exe = os.path.join(idf_python_env_path, 'bin', 'python')
        if os.path.exists(py_exe):
            return py_exe
    return None

def get_python():
    return get_idf_python() or sys.executable

def at_patch_external_if_config(chip):
    ext_module_cfg = os.environ.get('AT_EXT_MODULE_CFG')
    patch_dir = os.path.join(ext_module_cfg, 'patch') if ext_module_cfg and os.path.exists(os.path.join(ext_module_cfg, 'patch')) else None
    patch_tool = os.path.join(os.getcwd(), 'tools', 'patch.py')
    if patch_dir is not None and os.path.exists(patch_tool):
        cmd = [get_python(), patch_tool, patch_dir, chip, 'before_sdkconfig']
        if subprocess.call(cmd):
            raise Exception('apply external patches failed.')
        ESP_LOGI('external patches check completed for updates.')

def build_project(platform_name, module_name, silence, build_args):
    tool = os.path.join('esp-idf', 'tools', 'idf.py')
    env = os.environ.copy()
    for item in at_macro_pairs:
        env[item] = item
    env['ESP_AT_PROJECT_PLATFORM'] = f'PLATFORM_{platform_name}'
    env['ESP_AT_MODULE_NAME'] = module_name
    env['ESP_AT_PROJECT_PATH'] = os.getcwd()
    env['SILENCE'] = str(silence)

    extra_args = build_args.split() if isinstance(build_args, str) else list(build_args)
    cmd = [get_python(), tool, f'-DIDF_TARGET={platform_name.lower()}'] + extra_args
    ret = subprocess.call(cmd, env=env)
    if ret:
        raise Exception('idf.py build failed')

    flash_args_file = os.path.join('build', 'flash_project_args')
    if os.path.exists(flash_args_file):
        with open(flash_args_file, 'r') as rd_f:
            with open(os.path.join('build', 'download.config'), 'w') as wr_f:
                data = rd_f.read().splitlines()
                wr_f.write(' '.join(data))

def _is_csv_comment_or_empty(row):
    return (not row) or (not row[0].strip()) or row[0].lstrip().startswith('#')


def get_param_data_info(source_file, sheet_name):
    import csv
    filename, filetype = os.path.splitext(source_file)
    if filetype == '.csv':
        with open(source_file) as f:
            param_data_list = [row for row in csv.reader(f) if not _is_csv_comment_or_empty(row)]

    else:
        print('The file type is not supported.')
        exit()

    return param_data_list


def get_platform_and_module_lists():
    platform_lists = {}
    data_lists = get_param_data_info(
        os.path.join('components', 'customized_partitions', 'raw_data', 'factory_param', 'factory_param_data.csv'), 'Param_Data')

    headers = data_lists[0]

    nrows = len(data_lists)
    ncols = len(data_lists[0])
    platform_index = ncols
    module_name_index = ncols
    description_index = ncols
    for i in range(ncols):  # get platform index
        if headers[i] == 'platform':
            platform_index = i
            break

    for i in range(ncols):  # get module name index
        if headers[i] == 'module_name':
            module_name_index = i
            break

    for i in range(ncols):  # get description index
        if headers[i] == 'description':
            description_index = i
            break

    if platform_index == ncols:
        sys.exit('ERROR: Not found platform in header.')

    if module_name_index == ncols:
        sys.exit('ERROR: Not found module name in header.')

    if description_index == ncols:
        sys.exit('ERROR: Not found description in header.')

    for row in range(1, nrows):  # skip header
        data_list = data_lists[row]
        modules = []

        platform_name = data_list[platform_index].upper()
        module_name = data_list[module_name_index].upper()
        module_info = {'module_name': module_name, 'description': data_list[description_index]}
        if platform_name in platform_lists:
            platform_lists[platform_name].append(module_info)
        else:
            platform_lists[platform_name] = [module_info]

    return platform_lists


def choose_project_config():
    info = {}
    info_lists = get_platform_and_module_lists()
    platform_lists = list(info_lists.keys())
    module_info_file = os.path.join('build', 'module_info.json')
    if os.path.exists(module_info_file):
        with open(module_info_file, 'r') as f:
            info = json.load(f)
            if not 'platform' in info or not 'module' in info or not 'silence' in info:
                sys.exit(f'"{module_info_file}" configuration error, please delete and reconfigure it')
            platform_name = info['platform']
            module_name = info['module']

            if not platform_name in info_lists:
                sys.exit(f'"{module_info_file}" configuration error, please delete and reconfigure it')

            # get module_info
            found = False
            for index, module in enumerate(info_lists[platform_name]):
                if module_name == module['module_name']:
                    found = True
                    break

            if not found:
                sys.exit(f'"{module_info_file}" configuration error, please delete and reconfigure it')

            if info['silence'] != 0 and info['silence'] != 1:
                sys.exit(f'"{module_info_file}" configuration error, please delete and reconfigure it')

            return platform_name.replace('PLATFORM_', ''), module_name, info['silence']

    print('Platform name:')
    for i, platform in enumerate(platform_lists):
        print(f'{i + 1}. {platform}')

    platform_index = input(f'choose(range[1,{i + 1}]):')

    if (not platform_index.isdigit()) or (int(platform_index) - 1 > i):
        sys.exit('Invalid index')

    print('\r\nModule name:')
    platform_name = platform_lists[int(platform_index) - 1]
    info['platform'] = platform_name

    for i, module in enumerate(info_lists[platform_name]):
        mod_name = module['module_name']
        mod_desc = module['description']
        if len(mod_desc) > 0:
            print(f'{i + 1}. {mod_name}\t(Firmware description: {mod_desc})')
        else:
            print(f'{i + 1}. {mod_name}')
    module_index = input(f'choose(range[1,{i + 1}]):')

    if (not module_index.isdigit()) or (int(module_index) - 1 > i):
        sys.exit('Invalid index')

    module_name = info_lists[platform_name][int(module_index) - 1]['module_name']
    module = info_lists[platform_name][int(module_index) - 1]
    info['module'] = module_name
    info['description'] = module['description']

    print('\r\nEnable silence mode to remove some logs and reduce the firmware size?')
    print('0. No')
    print('1. Yes')
    silence_index = input('choose(range[0,1]):')

    if not silence_index.isdigit():
        sys.exit('Invalid index')

    if int(silence_index) == 0:
        info['silence'] = 0
    elif int(silence_index) == 1:
        info['silence'] = 1
    else:
        sys.exit('Invalid index')

    res = json.dumps(info)
    if not os.path.exists('build'):
        os.mkdir('build')

    with open(module_info_file, 'w+') as f:
        f.write(res)

    if os.path.exists('sdkconfig'):
        os.remove('sdkconfig')

    return platform_name.replace('PLATFORM_', ''), module_name, info['silence']

def reset_conflicting_env_variables():
    # Clear conflicting ESP-IDF/Python env vars from EIM or external shells while preserving IDF_TOOLS_PATH
    for var in CONFLICTING_IDF_ENV_VARS:
        os.environ.pop(var, None)

def setup_env_variables(from_install=False):
    ESP_LOGI('Ready to set up environment variables..')
    print(f'sys.platform is {sys.platform}')

    # clear stale IDF/Python variables before exporting this project's ESP-IDF environment
    reset_conflicting_env_variables()

    # set IDF_PATH
    idf_path = os.path.join(os.getcwd(), 'esp-idf')
    os.environ['IDF_PATH'] = idf_path

    if sys.platform == 'win32':
        os.environ.setdefault('PYTHONNOUSERSITE', 'True')

    install_cmd = 'python build.py install' if sys.platform == 'win32' else './build.py install'

    # get ESP-IDF environment variables
    cmd = [sys.executable, os.path.join('esp-idf', 'tools', 'idf_tools.py'), 'export', '--format=key-value']
    export_env = os.environ.copy()
    export_env['PYTHONIOENCODING'] = 'utf-8'
    export_env['PYTHONUTF8'] = '1'
    try:
        export_str = subprocess.check_output(cmd, env=export_env).decode('utf-8')
    except Exception as e:
        if from_install:
            raise Exception(f'Failed to export ESP-IDF environment ({e}); refusing to fall back to system Python')
        raise Exception(f'Failed to export ESP-IDF environment ({e}). Please run "{install_cmd}" first.')

    # extract each idf env variables and set them to system env variables
    for line in export_str.splitlines():
        if '=' not in line:
            continue
        key, value = line.split('=', 1)
        if key == 'PATH':
            current_path = os.environ.get('PATH', '')
            if sys.platform == 'win32' and '%PATH%' in value:
                value = value.replace('%PATH%', current_path)
            elif sys.platform != 'win32' and '$PATH' in value:
                value = value.replace('$PATH', current_path)
            elif current_path:
                value = value + sys_delimiter + current_path
        os.environ[key] = value

    env_path = os.environ.get('PATH')
    idf_python_env_path = os.environ.get('IDF_PYTHON_ENV_PATH')
    print(f'PATH is {env_path}')
    print(f'IDF_PYTHON_ENV_PATH is {idf_python_env_path}')

    py_env_path = get_idf_python()
    if not py_env_path:
        if from_install:
            raise Exception('ESP-IDF python environment was not exported properly; refusing to install packages into system Python')
        raise Exception(f'ESP-IDF python environment not found. Please run "{install_cmd}" first.')
    return py_env_path

def install_compilation_env(target):
    # set IDF_PATH explicitly for idf_tools.py
    os.environ['IDF_PATH'] = os.path.join(os.getcwd(), 'esp-idf')

    if sys.platform == 'win32':
        os.environ.setdefault('PYTHONNOUSERSITE', 'True')

    if get_at_origin() in preset_origins and not os.environ.get('IDF_GITHUB_ASSETS'):
        os.environ['IDF_GITHUB_ASSETS'] = 'dl.espressif.cn/github_assets'
        ESP_LOGI('Using Espressif China mirror for IDF_GITHUB_ASSETS: dl.espressif.cn/github_assets')

    # set up ESP-IDF tools
    ESP_LOGI('Ready to set up ESP-IDF tools..')
    idf_tools = os.path.join('esp-idf', 'tools', 'idf_tools.py')
    ret = subprocess.call([sys.executable, idf_tools, 'install-python-env'])
    if ret:
        raise Exception('set up ESP-IDF python-env failed')
    ret = subprocess.call([sys.executable, idf_tools, 'install', '--targets', target])
    if ret:
        raise Exception('set up ESP-IDF toolchains failed')

    # set up environment variables
    py_env_path = setup_env_variables(from_install=True)

    # install ESP-AT python packages into the ESP-IDF python environment
    ESP_LOGI('Ready to install ESP-AT python packages..')
    ret = subprocess.call([py_env_path, '-m', 'pip', 'install', '-r', 'requirements.txt'])
    if ret:
        raise Exception('install ESP-AT python packages failed!')

    cmd_prefix = 'python ' if sys.platform == 'win32' else './'
    print(f'\r\nAll done! You can now run:\r\n\r\n  {cmd_prefix}build.py build\r\n')

LINUX_PREREQ_CMDS = {
    'apt-get': 'sudo apt-get install git wget flex bison gperf python3 python3-pip python3-venv python3-setuptools cmake ninja-build ccache libffi-dev libssl-dev dfu-util libusb-1.0-0',
    'dnf': 'sudo dnf install git wget flex bison gperf python3 python3-pip python3-setuptools cmake ninja-build ccache dfu-util libusbx',
    'yum': 'sudo yum install git wget flex bison gperf python3 python3-pip python3-setuptools cmake ninja-build ccache dfu-util libusbx',
    'pacman': 'sudo pacman -S --needed gcc git make flex bison gperf python python-pip python-setuptools cmake ninja ccache dfu-util libusb',
}

def detect_linux_package_manager():
    os_id = ''
    id_like = ''
    try:
        with open('/etc/os-release') as f:
            for line in f:
                if line.startswith('ID='):
                    os_id = line.split('=', 1)[1].strip().strip('"').lower()
                elif line.startswith('ID_LIKE='):
                    id_like = line.split('=', 1)[1].strip().strip('"').lower()
    except OSError:
        pass

    hint = ' '.join((os_id, id_like))
    if any(name in hint for name in ('debian', 'ubuntu')):
        candidates = ('apt-get',)
    elif any(name in hint for name in ('fedora', 'rhel', 'centos', 'rocky', 'alma')):
        candidates = ('dnf', 'yum')
    elif 'arch' in hint:
        candidates = ('pacman',)
    else:
        candidates = ('apt-get', 'dnf', 'yum', 'pacman')

    for pkg_mgr in candidates:
        if shutil.which(pkg_mgr):
            return pkg_mgr
    return None

def install_prerequisites():
    # install ESP-IDF prerequisites
    ESP_LOGI('Ready to install ESP-IDF prerequisites..')
    cmd = ''
    if sys.platform == 'linux':
        pkg_mgr = detect_linux_package_manager()
        cmd = LINUX_PREREQ_CMDS.get(pkg_mgr)
        if not cmd:
            manual_cmds = '\n'.join(f'  - {v}' for v in LINUX_PREREQ_CMDS.values())
            raise Exception(f'unsupported Linux package manager. Please install ESP-IDF prerequisites manually by running one of the following commands:\n{manual_cmds}')
        ESP_LOGI(f'Using package manager: {pkg_mgr}')
    elif sys.platform == 'darwin':
        cmd = 'brew install cmake ninja dfu-util ccache python3'
    elif sys.platform == 'win32':
        print('Skipping OS package installation on Windows; please ensure Git and Python 3.11 or later are installed. build.py will set up ESP-IDF tools and Python environment.')
    else:
        raise Exception(f'unsupported platform: {sys.platform} till now.')

    if cmd and not os.environ.get('HAS_IDF_PREREQUISITES'):
        ret = subprocess.call(cmd, shell=True)
        if ret:
            raise Exception(f'install prerequisites failed! Please manually run:\r\n{cmd}')

def get_doc_target():
    command = ['git', 'rev-parse', '--abbrev-ref', 'HEAD']
    try:
        result = subprocess.check_output(command).decode().strip()
    except Exception as e:
        raise Exception(f'cannot fetch the branch name: {e}')
    if not result.startswith('release'):
        return 'latest'
    return result.replace('/', '-')

"""
TODOs:
  1. optimise ESP-IDF clone and version update workflow
  2. optimise ESP-AT and ESP-IDF tools/packages install workflow
"""
def main():
    if sys.platform == 'win32':
        if colorama_init is not None:
            colorama_init(autoreset=True)
        else:
            os.system('')
    argv = sys.argv[1:]

    # clear conflicting ESP-IDF/Python variables inherited from EIM or external shells
    reset_conflicting_env_variables()

    # install prerequisites
    if (len(argv) == 1 and sys.argv[1] == 'install'):
        install_prerequisites()

    platform_name, module_name, silence = choose_project_config()
    if platform_name.lower() in at_targets:
        ESP_LOGI(f'Platform name:{platform_name}\tModule name:{module_name}\tSilence:{silence}')
    else:
        ESP_LOGE(f'Unsupported platform: <{platform_name}> till now.')
        sys.exit(2)

    at_submodules_update(platform_name, module_name)

    if (len(argv) == 1 and sys.argv[1] == 'install'):
        # install tools and packages only after esp-idf cloned
        install_compilation_env(platform_name.lower())
        sys.exit(0)
    elif len(argv) == 0:
        ESP_LOGE(f'Incorrect usage, please refer to https://docs.espressif.com/projects/esp-at/en/{get_doc_target()}/{platform_name.lower()}/Compile_and_Develop/How_to_clone_project_and_compile_it.html for more details.')
        sys.exit(0)

    setup_env_variables()

    # apply possible external patches to source code
    at_patch_external_if_config(platform_name.lower())

    build_project(platform_name, module_name, silence, argv)

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        ESP_LOGE(f'A fatal error occurred: {e}')
        sys.exit(2)
