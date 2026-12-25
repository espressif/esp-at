# SPDX-FileCopyrightText: 2026 Espressif Systems (Shanghai) CO LTD
# SPDX-License-Identifier: Apache-2.0

import json
import os
import sys


def _append_sdkconfig(lines):
    sdkconfig_file = os.environ['at_sdkconfig_file']
    with open(sdkconfig_file, 'a', encoding='utf-8', newline='\n') as f:
        for line in lines:
            f.write(f'{line}\n')


def setup_env_variables():
    platform = os.environ['PLATFORM']
    module_name = os.environ['MODULE_NAME']
    silence = os.environ['SILENCE']
    workspace = os.environ['GITHUB_WORKSPACE']

    os.makedirs('build', exist_ok=True)
    with open(os.path.join('build', 'module_info.json'), 'w', encoding='utf-8') as f:
        json.dump({'platform': platform, 'module': module_name, 'silence': int(silence)}, f)

    module_cfg_dir = os.path.join(workspace, 'module_config', f'module_{module_name.lower()}')
    if not os.path.isdir(module_cfg_dir):
        platform_name = platform.removeprefix('PLATFORM_').lower()
        module_cfg_dir = os.path.join(workspace, 'module_config', f'module_{platform_name}_default')
    print(f'current configuration dir: {module_cfg_dir}')

    if silence == '0':
        at_sdkconfig_file = os.path.join(module_cfg_dir, 'sdkconfig.defaults')
    elif silence == '1':
        at_sdkconfig_file = os.path.join(module_cfg_dir, 'sdkconfig_silence.defaults')
    else:
        at_sdkconfig_file = 'na'
    print(f'current sdkconfig file: {at_sdkconfig_file}')

    firmware_from = f"{os.environ['GITHUB_SERVER_URL']}/{os.environ['GITHUB_REPOSITORY']}"
    print(f'AT firmware from {firmware_from}')

    with open(os.environ['GITHUB_ENV'], 'a', encoding='utf-8', newline='\n') as f:
        f.write(f'module_cfg_dir={module_cfg_dir}\n')
        f.write(f'at_sdkconfig_file={at_sdkconfig_file}\n')
        f.write(f'ESP_AT_FIRMWARE_FROM={firmware_from}\n')


def enable_at_debug():
    _append_sdkconfig([
        'CONFIG_LOG_DEFAULT_LEVEL_DEBUG=y',
        'CONFIG_MBEDTLS_DEBUG=y',
        'CONFIG_AT_DEBUG=y',
        'CONFIG_AT_NET_DEBUG=y',
    ])


def enable_all_wifi_cmds():
    _append_sdkconfig([
        'CONFIG_AT_WS_COMMAND_SUPPORT=y',
        'CONFIG_AT_FS_COMMAND_SUPPORT=y',
        'CONFIG_AT_DRIVER_COMMAND_SUPPORT=y',
        'CONFIG_AT_EAP_COMMAND_SUPPORT=y',
        'CONFIG_AT_WEB_SERVER_SUPPORT=y',
        'CONFIG_AT_WEB_CAPTIVE_PORTAL_ENABLE=y',
    ])


def disable_all_wifi_cmds():
    _append_sdkconfig([
        'CONFIG_AT_WS_COMMAND_SUPPORT=n',
        'CONFIG_AT_FS_COMMAND_SUPPORT=n',
        'CONFIG_AT_ETHERNET_SUPPORT=n',
        'CONFIG_AT_EAP_COMMAND_SUPPORT=n',
        'CONFIG_AT_DRIVER_COMMAND_SUPPORT=n',
        'CONFIG_AT_WEB_SERVER_SUPPORT=n',
        'CONFIG_AT_WEB_CAPTIVE_PORTAL_ENABLE=n',
        'CONFIG_AT_OTA_SUPPORT=n',
        'CONFIG_AT_MDNS_COMMAND_SUPPORT=n',
        'CONFIG_AT_WPS_COMMAND_SUPPORT=n',
        'CONFIG_AT_SMARTCONFIG_COMMAND_SUPPORT=n',
        'CONFIG_AT_PING_COMMAND_SUPPORT=n',
        'CONFIG_AT_MQTT_COMMAND_SUPPORT=n',
        'CONFIG_AT_HTTP_COMMAND_SUPPORT=n',
        'CONFIG_AT_SIGNALING_COMMAND_SUPPORT=n',
        'CONFIG_ESP_WIFI_SLP_IRAM_OPT=n',
    ])


def disable_official_ota_cmd():
    _append_sdkconfig(['CONFIG_AT_OTA_SUPPORT=n'])


def enable_ethernet_cmds():
    _append_sdkconfig(['CONFIG_AT_ETHERNET_SUPPORT=y'])


def enable_bt_cmds():
    # TODO: Remove BT A2DP support if it remains unused
    _append_sdkconfig([
        'CONFIG_AT_BT_COMMAND_SUPPORT=y',
        'CONFIG_AT_BT_SPP_COMMAND_SUPPORT=y',
    ])


def enable_ble_cmds():
    _append_sdkconfig(['CONFIG_AT_BLE_COMMAND_SUPPORT=y'])


def disable_ble_cmds():
    _append_sdkconfig([
        'CONFIG_AT_BLE_COMMAND_SUPPORT=n',
        'CONFIG_AT_BLE_HID_COMMAND_SUPPORT=n',
        'CONFIG_AT_BLUFI_COMMAND_SUPPORT=n',
        'CONFIG_AT_BT_COMMAND_SUPPORT=n',
    ])


def enlarge_app_partition():
    path = os.path.join(os.environ['module_cfg_dir'], 'partitions_at.csv')
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    app0_size = app1_size = None
    for line in lines:
        parts = [p.strip() for p in line.split(',')]
        if len(parts) >= 5 and parts[0] == 'ota_0':
            app0_size = int(parts[4], 0)
        elif len(parts) >= 5 and parts[0] == 'ota_1':
            app1_size = int(parts[4], 0)

    if app0_size is None or app1_size is None:
        raise SystemExit(f'Failed to find ota_0/ota_1 in {path}')

    new_size = hex(app0_size + app1_size)
    out = []
    for line in lines:
        parts = line.split(',')
        if len(parts) >= 5 and parts[0].strip() == 'ota_1':
            continue
        if len(parts) >= 5 and parts[0].strip() == 'ota_0':
            parts[4] = f' {new_size}' + ('\n' if len(parts) == 5 else '')
            line = ','.join(parts)
        out.append(line)

    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.writelines(out)


ACTIONS = {
    'setup_env_variables': setup_env_variables,
    'enable_at_debug': enable_at_debug,
    'enable_all_wifi_cmds': enable_all_wifi_cmds,
    'disable_all_wifi_cmds': disable_all_wifi_cmds,
    'disable_official_ota_cmd': disable_official_ota_cmd,
    'enable_ethernet_cmds': enable_ethernet_cmds,
    'enable_bt_cmds': enable_bt_cmds,
    'enable_ble_cmds': enable_ble_cmds,
    'disable_ble_cmds': disable_ble_cmds,
    'enlarge_app_partition': enlarge_app_partition,
}


def main():
    if len(sys.argv) < 2:
        raise SystemExit(f"Usage: {sys.argv[0]} <{'|'.join(ACTIONS)}> [...]")
    for action in sys.argv[1:]:
        if action not in ACTIONS:
            raise SystemExit(f'Unknown action: {action}')
        ACTIONS[action]()


if __name__ == '__main__':
    main()
