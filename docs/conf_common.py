#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# SPDX-FileCopyrightText: 2024-2026 Espressif Systems (Shanghai) CO LTD
# SPDX-License-Identifier: Apache-2.0

from __future__ import print_function, unicode_literals

import os
import os.path
import subprocess
import sys

docs_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, docs_dir)

from at_extensions.idf_env import prepare_idf_env  # noqa: E402

prepare_idf_env()

#ESP_DOCS_PATH = os.environ['ESP_DOCS_PATH']

try:
    from esp_docs.conf_docs import *  # noqa: F403,F401
except ImportError:
    import os
    import sys
    sys.path.insert(0, os.path.abspath(ESP_DOCS_PATH))
    from conf_docs import *  # noqa: F403,F401

SPI_DOCS = ['Compile_and_Develop/How_to_implement_SPI_AT.rst']

SDIO_DOCS = ['Compile_and_Develop/How_to_implement_SDIO_AT.rst']

CLASSIC_BT_DOCS = ['AT_Command_Set/BT_AT_Commands.rst',
                   'Compile_and_Develop/how_to_enable_at_classic_bluetooth.rst',
                   'AT_Command_Examples/classic_bluetooth_at_examples.rst']

BLE_DOCS = ['AT_Command_Examples/bluetooth_le_at_examples.rst',
            'Compile_and_Develop/How_to_customize_BLE_services.rst',
            'Compile_and_Develop/How_to_implement_BLE_OTA_update.rst',
            'AT_Command_Set/BLE_AT_Commands.rst',
            'AT_Command_Set/BLE_OTA_AT_Commands.rst']


ETHERNET_DOCS = ['AT_Command_Set/Ethernet_AT_Commands.rst',
                 'Compile_and_Develop/How_to_enable_ESP_AT_Ethernet.rst',
                 'AT_Command_Examples/Ethernet_AT_Examples.rst']

RAINMAKER_DOCS = ['Customized_AT_Commands_and_Firmware/RainMaker_AT/index_of_abbreviations.rst',
                  'Customized_AT_Commands_and_Firmware/RainMaker_AT/index.rst',
                  'Customized_AT_Commands_and_Firmware/RainMaker_AT/RainMaker_AT_Command_Set.rst',
                  'Customized_AT_Commands_and_Firmware/RainMaker_AT/RainMaker_AT_Examples.rst',
                  'Customized_AT_Commands_and_Firmware/RainMaker_AT/RainMaker_AT_OTA_Guide.rst']

ESP32_DOCS = SDIO_DOCS + CLASSIC_BT_DOCS + BLE_DOCS + ETHERNET_DOCS

ESP32C2_DOCS = SPI_DOCS + BLE_DOCS

ESP32C3_DOCS = SPI_DOCS + BLE_DOCS + RAINMAKER_DOCS

ESP32C5_DOCS = SPI_DOCS + SDIO_DOCS + BLE_DOCS

ESP32C6_DOCS = SPI_DOCS + SDIO_DOCS + BLE_DOCS

ESP32C61_DOCS = SPI_DOCS + SDIO_DOCS + BLE_DOCS

ESP32S2_DOCS = []

# format: {tag needed to include: documents to include}
# Tags are chip names passed by build-docs -t <target> (e.g. esp32, esp32c3).
conditional_include_dict = {
                            'esp32': ESP32_DOCS,
                            'esp32c2': ESP32C2_DOCS,
                            'esp32c3': ESP32C3_DOCS,
                            'esp32c5': ESP32C5_DOCS,
                            'esp32c6': ESP32C6_DOCS,
                            'esp32c61': ESP32C61_DOCS,
                            'esp32s2': ESP32S2_DOCS,
                            }

extensions += ['sphinx_copybutton',
               # Note: order is important here, events must
               # be registered by one extension before they can be
               # connected to another extension
               'at_extensions.idf_build_system',
               'esp_docs.idf_extensions.gen_defines',
               'esp_docs.esp_extensions.run_doxygen',
               ]

# link roles config
github_repo = 'espressif/esp-at'

# context used by sphinx_idf_theme
html_context['github_user'] = 'espressif'
html_context['github_repo'] = 'esp-at'

idf_targets = ['esp32', 'esp32c2', 'esp32c3', 'esp32c5', 'esp32c6', 'esp32c61', 'esp32s2']
languages = ['en', 'zh_CN']

google_analytics_id = 'G-R6EJ3YJP4G'

project_homepage = 'https://github.com/espressif/esp-at'

html_static_path = ['../_static']

# Extra options required by sphinx_idf_theme
project_slug = 'esp-at'

versions_url = './_static/js/at_versions.js'

# Final PDF filename format should be: <pdf_file_prefix>-<language>-<version>-<target>.pdf
# set <pdf_file_prefix>
pdf_file_prefix = 'esp-at'

# set <version>
branch_name = subprocess.check_output(['git', 'rev-parse', '--abbrev-ref', 'HEAD']).strip().decode('utf-8')
branch_name = os.getenv('CI_COMMIT_REF_NAME', branch_name)
if branch_name == 'master':
    version = 'latest'
else:
    version = branch_name.replace('/', '-')

# Check link anchors globally; skip anchor validation for selected URL patterns
linkcheck_anchors = True
linkcheck_anchors_ignore_for_url = [
    r'https://github\.com/.*',
    # man7.org uses name anchors without id attributes; linkcheck cannot match them
    r'https://man7\.org/linux/man-pages/man7/socket\.7\.html',
    r'https://man7\.org/linux/man-pages/man7/tcp\.7\.html',
    # ESP Product Selector is a SPA; hash routes are not verifiable by linkcheck
    r'https://products\.espressif\.com/.*',
]

linkcheck_exclude_documents = ['index',  # several false positives due to the way we link to different sections
                                ]

# URLs to ignore during linkcheck
linkcheck_ignore = [
    # component_file / project_file / example roles: GitHub blob/tree/raw links
    # (404 when CI commit is not on remote; 429 rate limit)
    r'https://github\.com/espressif/esp-at/(blob|tree|raw)/.*',
    # GitHub issues/new redirects to login page during automated checks
    r'https://github\.com/espressif/esp-at/issues/new.*',
    # External sites that reject linkcheck user-agent (403)
    r'https://linux\.die\.net/.*',
    r'https://netcat\.sourceforge\.net/.*',
    r'https://blog\.csdn\.net/.*',
    r'https://pan\.baidu\.com/s/.*',
    r'https://mp\.weixin\.qq\.com/s?.*',
]
