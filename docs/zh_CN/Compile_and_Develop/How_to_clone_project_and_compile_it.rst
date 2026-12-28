本地编译 ESP-AT 工程
=============================

{IDF_TARGET_COMPILE_MNAME: default="undefined", esp32="WROOM-32", esp32c2="ESP32C2-4MB", esp32c3="MINI-1", esp32c5="ESP32C5-4MB", esp32c6="ESP32C6-4MB", esp32c61="ESP32C61-4MB", esp32s2="MINI"}
{IDF_TARGET_PRODUCT_NAME: default="undefined", esp32="ESP32-WROOM-32D", esp32c2="ESP8684-MINI-1 4MB", esp32c3="ESP32-C3-MINI-1", esp32c5="ESP32-C5-WROOM-1", esp32c6="ESP32-C6-MINI-1", esp32c61="ESP32-C61-WROOM-1", esp32s2="ESP32-S2-MINI"}
{IDF_TARGET_VER: default="6.1"}

:link_to_translation:`en:[English]`

.. only:: esp32 or esp32c3 or esp32c5 or esp32c6 or esp32c61

  本文档详细介绍了如何本地编译 ESP-AT 工程，并将生成的固件烧录到 {IDF_TARGET_NAME} 设备中。当默认的 :doc:`官方发布的固件 <../AT_Binary_Lists/index>` 无法满足需求时，如你需要自定义 :doc:`AT 端口管脚 <How_to_set_AT_port_pin>`、:doc:`低功耗蓝牙服务 <How_to_customize_BLE_services>` 以及 :doc:`分区 <How_to_customize_partitions>` 等，那么就需要编译 ESP-AT 工程。

.. only:: esp32c2 or esp32s2

  本文档详细介绍了如何本地编译 ESP-AT 工程，并将生成的固件烧录到 {IDF_TARGET_NAME} 设备中。当默认的 :doc:`官方发布的固件 <../AT_Binary_Lists/index>` 无法满足需求时，如你需要自定义 :doc:`AT 端口管脚 <How_to_set_AT_port_pin>` 以及 :doc:`分区 <How_to_customize_partitions>` 等，那么就需要编译 ESP-AT 工程。

如果本地编译 ESP-AT 工程有困难，或者需要修改的代码量较少，推荐你通过 :doc:`如何在 GitHub 网页上编译 ESP-AT 工程 <How_to_build_project_with_web_page>`。

.. _esp-at-started-steps:

详细步骤
^^^^^^^^^^^^^

请根据下方详细步骤，完成 ESP-AT 工程的克隆、环境安装、配置、编译以及烧录。**推荐你优先选择 Linux 系统开发。**

* :ref:`esp-at-idf-prerequisites`
* :ref:`esp-at-get-at-sdk`
* :ref:`esp-at-install-env`
* :ref:`esp-at-hardware-connection`
* :ref:`esp-at-project-config`
* :ref:`esp-at-project-build`
* :ref:`esp-at-project-flash`
* :ref:`esp-at-project-advanced-usage`

.. _esp-at-idf-prerequisites:

第一步：ESP-IDF 快速入门
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

在编译 ESP-AT 工程之前，请先学习使用 ESP-IDF，因为 ESP-AT 是基于 ESP-IDF 开发的。

请你根据 `ESP-IDF v{IDF_TARGET_VER} 快速入门文档 <https://docs.espressif.com/projects/esp-idf/zh_CN/release-v{IDF_TARGET_VER}/{IDF_TARGET_PATH_NAME}/get-started/index.html>`__ 的指导，完成 ``hello_world`` 工程的配置、编译以及下载固件至 {IDF_TARGET_NAME} 开发板等步骤。

.. note::

  此步骤不是必须的，但如果你是初学者，强烈建议你完成此步骤，以熟悉 ESP-IDF 并确保顺利进行以下步骤。

完成上一步的 ESP-IDF 快速入门后，便可以开始下面的 ESP-AT 工程的编译。

.. _esp-at-get-at-sdk:

第二步：获取 ESP-AT
^^^^^^^^^^^^^^^^^^^^^^^

编译 ESP-AT 工程需下载乐鑫提供的软件库文件 ESP-AT 仓库。

打开终端，切换到你要保存 ESP-AT 的工作目录，使用 ``git clone`` 命令克隆远程仓库，获取 ESP-AT 的本地副本。以下是不同操作系统的获取方式。

- Linux 或 macOS

  请确保已安装 Git 与 Python 3.11 及以上版本。

  ::

    cd ~/esp
    git clone https://github.com/espressif/esp-at.git

- Windows

  推荐使用 `ESP-IDF 安装管理器 (EIM) <https://dl.espressif.com/dl/eim/>`__ 安装基础工具并打开终端，或者直接安装 Git 与 Python 3.11 及以上版本后，在 PowerShell / CMD 中操作。``build.py`` 会自动为当前工程创建并使用独立的 ESP-IDF v{IDF_TARGET_VER} Python 环境与工具链，兼容现有 EIM 或其他版本的 ESP-IDF 环境（并可复用 ``IDF_TOOLS_PATH`` 工具缓存）。

  ::

    cd %userprofile%\esp
    git clone https://github.com/espressif/esp-at.git

如果你在中国或无法访问 GitHub 的地区，可以通过以下镜像更快地克隆 ESP-AT：``git clone --filter=blob:none https://git.espressif.com.cn/espressif/esp-at.git``。

ESP-AT 将下载至 Linux 和 macOS 的 ``~/esp/esp-at``、Windows 的 ``%userprofile%\esp\esp-at``。

.. note::

    在本文档中，Linux 和 macOS 操作系统中 ESP-AT 的默认安装路径为 ``~/esp``；Windows 操作系统的默认路径为 ``%userprofile%\esp``。你也可以将 ESP-AT 安装在任何其它路径下，但请注意在使用命令行时进行相应替换。注意，ESP-AT 不支持带有空格的路径。

.. _esp-at-install-env:

第三步：安装环境
^^^^^^^^^^^^^^^^^^^^^^^

运行项目工具 ``install`` 来安装环境。此安装工具将自动安装依赖的 Python 包、ESP-IDF 仓库以及 ESP-IDF 依赖的编译器、工具等。

- Linux 或 macOS

  ::

    ./build.py install

- Windows

  ::

    python build.py install

如果是第一次安装环境，请为 {IDF_TARGET_NAME} 设备选择以下配置选项。

  - 选择 ``Platform name``，例如 {IDF_TARGET_NAME} 系列设备选择 ``PLATFORM_{IDF_TARGET_CFG_PREFIX}``。``Platform name`` 由 :component_file:`factory_param_data.csv <customized_partitions/raw_data/factory_param/factory_param_data.csv>` 定义。
  - 选择 ``Module name``，例如 {IDF_TARGET_PRODUCT_NAME} 模组选择 ``{IDF_TARGET_COMPILE_MNAME}``。``Module name`` 由 :component_file:`factory_param_data.csv <customized_partitions/raw_data/factory_param/factory_param_data.csv>` 定义。

  .. _esp-at_silence_mode_cfg:

  - 在选择启用或禁用 silence mode 之前，请先阅读 :doc:`文档 <../Compile_and_Develop/How_to_configure_silence_mode>`，了解 silence mode。一般情况下请禁用。
  - 如果 ``build/module_info.json`` 文件存在，上述三个配置选项将不会出现。如果你想重新配置模组信息，可以运行 ``./build.py config`` 命令（Windows 为 ``python build.py config``），或删除该文件后重新执行命令。注意：重新执行 ``config``，或在已有配置下为 ``install`` 指定 ``--platform`` / ``--module`` / ``--silence`` 覆盖参数（即使所选值与原配置相同），均会清空已通过归属校验的 ``build/`` 目录中的旧构建产物（包含 ``build/factory/`` 下的量产固件），并将原有 ``sdkconfig`` 依次备份为 ``sdkconfig.old`` 或 ``sdkconfig.old.N``；如需保留已生成的固件，请提前复制到 ``build/`` 目录外。已有配置下不带覆盖参数执行 ``install`` 不会触发该清理。

  .. only:: esp32

    以设置 ``Platform name`` 为 ``ESP32``，``Module name`` 为 ``WROOM-32``，并启用 silence mode 为例：

    .. code-block:: none

        $ ./build.py install
        Ready to install ESP-IDF prerequisites..

        ... (more lines of install ESP-IDF prerequisites)

        Platform name:
        1. PLATFORM_ESP32
        ...
        choose(range[1,7]):1

        Module name:
        1. WROOM-32 (Firmware description: ...)
        ...
        choose(range[1,7]):1

        Enable silence mode to remove some logs and reduce the firmware size?
        0. No
        1. Yes
        choose(range[0,1]):1
        Platform name:ESP32 Module name:WROOM-32 Silence:1
        Cloning into 'esp-idf'...

        ... (more lines of clone esp-idf)

        Ready to set up ESP-IDF tools..

        ... (more lines of set up ESP-IDF tools)

        All done! You can now run:

        ./build.py build

  .. only:: esp32c2

    以设置 ``Platform name`` 为 ``ESP32C2``，``Module name`` 为 ``ESP32C2-4MB``，并禁用 silence mode 为例：

    .. code-block:: none

        $ ./build.py install
        Ready to install ESP-IDF prerequisites..

        ... (more lines of install ESP-IDF prerequisites)

        Platform name:
        ...
        3. PLATFORM_ESP32C2
        ...
        choose(range[1,7]):3

        Module name:
        ...
        2. ESP32C2-4MB (Firmware description: ...)
        ...
        choose(range[1,7]):2

        Enable silence mode to remove some logs and reduce the firmware size?
        0. No
        1. Yes
        choose(range[0,1]):0
        Platform name:ESP32C2 Module name:ESP32C2-4MB Silence:0
        Cloning into 'esp-idf'...

        ... (more lines of clone esp-idf)

        Ready to set up ESP-IDF tools..

        ... (more lines of set up ESP-IDF tools)

        All done! You can now run:

        ./build.py build

  .. only:: esp32c3

    以设置 ``Platform name`` 为 ``ESP32C3``，``Module name`` 为 ``MINI-1``，并禁用 silence mode 为例：

    .. code-block:: none

        $ ./build.py install
        Ready to install ESP-IDF prerequisites..

        ... (more lines of install ESP-IDF prerequisites)

        Platform name:
        ...
        2. PLATFORM_ESP32C3
        ...
        choose(range[1,7]):2

        Module name:
        1. MINI-1 (Firmware description: ...)
        ...
        choose(range[1,2]):1

        Enable silence mode to remove some logs and reduce the firmware size?
        0. No
        1. Yes
        choose(range[0,1]):0
        Platform name:ESP32C3 Module name:MINI-1 Silence:0
        Cloning into 'esp-idf'...

        ... (more lines of clone esp-idf)

        Ready to set up ESP-IDF tools..

        ... (more lines of set up ESP-IDF tools)

        All done! You can now run:

        ./build.py build

  .. only:: esp32c5

    以设置 ``Platform name`` 为 ``ESP32C5``，``Module name`` 为 ``ESP32C5-4MB``，并禁用 silence mode 为例：

    .. code-block:: none

        $ ./build.py install
        Ready to install ESP-IDF prerequisites..

        ... (more lines of install ESP-IDF prerequisites)

        Platform name:
        ...
        4. PLATFORM_ESP32C5
        ...
        choose(range[1,7]):4

        Module name:
        1. ESP32C5-4MB (Firmware description: ...)
        ...
        choose(range[1,3]):1

        Enable silence mode to remove some logs and reduce the firmware size?
        0. No
        1. Yes
        choose(range[0,1]):0
        Platform name:ESP32C5 Module name:ESP32C5-4MB Silence:0

        Cloning into 'esp-idf'...

        ... (more lines of clone esp-idf)

        Ready to set up ESP-IDF tools..

        ... (more lines of set up ESP-IDF tools)

        All done! You can now run:

        ./build.py build

  .. only:: esp32c6

    以设置 ``Platform name`` 为 ``ESP32C6``，``Module name`` 为 ``ESP32C6-4MB``，并禁用 silence mode 为例：

    .. code-block:: none

        $ ./build.py install
        Ready to install ESP-IDF prerequisites..

        ... (more lines of install ESP-IDF prerequisites)

        Platform name:
        ...
        5. PLATFORM_ESP32C6
        ...
        choose(range[1,7]):5

        Module name:
        1. ESP32C6-4MB (Firmware description: ...)
        choose(range[1,1]):1

        Enable silence mode to remove some logs and reduce the firmware size?
        0. No
        1. Yes
        choose(range[0,1]):0
        Platform name:ESP32C6 Module name:ESP32C6-4MB Silence:0

        Cloning into 'esp-idf'...

        ... (more lines of clone esp-idf)

        Ready to set up ESP-IDF tools..

        ... (more lines of set up ESP-IDF tools)

        All done! You can now run:

        ./build.py build

  .. only:: esp32c61

    以设置 ``Platform name`` 为 ``ESP32C61``，``Module name`` 为 ``ESP32C61-4MB``，并禁用 silence mode 为例：

    .. code-block:: none

        $ ./build.py install
        Ready to install ESP-IDF prerequisites..

        ... (more lines of install ESP-IDF prerequisites)

        Platform name:
        ...
        6. PLATFORM_ESP32C61
        ...
        choose(range[1,7]):6

        Module name:
        1. ESP32C61-4MB (Firmware description: ...)
        ...
        choose(range[1,2]):1

        Enable silence mode to remove some logs and reduce the firmware size?
        0. No
        1. Yes
        choose(range[0,1]):0
        Platform name:ESP32C61 Module name:ESP32C61-4MB Silence:0

        Cloning into 'esp-idf'...

        ... (more lines of clone esp-idf)

        Ready to set up ESP-IDF tools..

        ... (more lines of set up ESP-IDF tools)

        All done! You can now run:

        ./build.py build

  .. only:: esp32s2

    以设置 ``Platform name`` 为 ``ESP32S2``，``Module name`` 为 ``MINI``，并禁用 silence mode 为例：

    .. code-block:: none

        $ ./build.py install
        Ready to install ESP-IDF prerequisites..

        ... (more lines of install ESP-IDF prerequisites)

        Platform name:
        ...
        7. PLATFORM_ESP32S2
        choose(range[1,7]):7

        Module name:
        1. MINI (Firmware description: ...)
        choose(range[1,1]):1

        Enable silence mode to remove some logs and reduce the firmware size?
        0. No
        1. Yes
        choose(range[0,1]):0
        Platform name:ESP32S2 Module name:MINI Silence:0

        Cloning into 'esp-idf'...

        ... (more lines of clone esp-idf)

        Ready to set up ESP-IDF tools..

        ... (more lines of set up ESP-IDF tools)

        All done! You can now run:

        ./build.py build

.. _esp-at-hardware-connection:

第四步：连接设备
^^^^^^^^^^^^^^^^

使用 USB 线将你的 {IDF_TARGET_NAME} 设备连接到 PC 上，以下载固件和输出日志，详情请见 :doc:`../Get_Started/Hardware_connection`。注意，如果你在编译过程中不发送 AT 命令和接收 AT 响应，则不需要建立 "AT 命令/响应" 连接。关于更改默认端口管脚的信息请参考 :doc:`How_to_set_AT_port_pin`。

.. _esp-at-project-config:

第五步：配置工程
^^^^^^^^^^^^^^^^

运行项目工具 ``menuconfig`` 来配置。

- Linux 或 macOS

  ::

    ./build.py menuconfig

- Windows

  ::

    python build.py menuconfig

如果以上所有步骤都正确，则会弹出下面的菜单：

.. figure:: ../../_static/project-configuration.png
   :align: center
   :alt: 工程配置 - 主窗口
   :figclass: align-center

   工程配置 - 主窗口

此菜单可以用来配置工程，如更改 AT 端口管脚、启用经典蓝牙功能等，如果不修改配置，则按照默认配置编译工程。

.. _esp-at-project-build:

第六步：编译工程
^^^^^^^^^^^^^^^^

运行以下命令编译工程。

- Linux 或 macOS

::

  ./build.py build

- Windows

::

  python build.py build

如果启用了蓝牙功能，固件尺寸会大大增加。请确保它不超过 ota 分区的大小。

.. note::

  如果工程启用了压缩 OTA（例如默认分区中 ``ota_1`` 仅用于存放压缩后的 OTA 固件），编译过程中可能会出现类似 ``Warning: 1/2 app partitions are too small for binary esp-at.bin ... Part 'ota_1' ... (overflow ...)`` 的告警。只要压缩后的固件（``build/custom_ota_binaries/esp-at.bin.xz.packed``）未超过 ``ota_1`` 分区大小，且未压缩固件未超过 ``ota_0`` 分区大小，即可忽略此告警。

编译完成后会在 ``build/factory`` 路径下生成打包好的量产固件。更多信息请参见 :doc:`esp-at_firmware_differences`。

.. _esp-at-project-flash:

第七步：烧录到设备
^^^^^^^^^^^^^^^^^^^^^^

运行以下命令将生成的固件烧录到 {IDF_TARGET_NAME} 设备上。

- Linux 或 macOS

::

  ./build.py -p (PORT) flash

- Windows

::

  python build.py -p (PORT) flash

注意请用 {IDF_TARGET_NAME} 设备的串口名称替换 ``(PORT)``。或者按照提示信息将固件烧录到 flash 中。仍然需要注意替换 ``(PORT)``。

如果 ESP-AT bin 不能启动，并且打印出 "ota data partition invalid"，请运行 ``python build.py erase_flash`` 来擦除整个 flash，然后重新烧录 AT 固件。

.. _esp-at-project-advanced-usage:

build.py 进阶用法
^^^^^^^^^^^^^^^^^^^^^^

``build.py`` 脚本是基于 `idf.py <https://docs.espressif.com/projects/esp-idf/zh_CN/release-v{IDF_TARGET_VER}/{IDF_TARGET_PATH_NAME}/api-guides/build-system.html#idf-py>`__ 封装的工具（即 ``idf.py <cmd>`` 功能均包含在 ``build.py <cmd>`` 里）。运行以下命令可查看 ``build.py`` 的帮助信息（完成环境安装后，可运行 ``build.py --help-idf`` 查看完整的 ``idf.py`` 帮助，或运行 ``build.py <cmd> --help`` 查看单个 ``idf.py`` 子命令的帮助）。

- Linux 或 macOS

::

  ./build.py --help

- Windows

::

  python build.py --help

除透传 ``idf.py`` 命令外，``build.py`` 还提供以下常用命令与选项（Windows 请将 ``./build.py`` 替换为 ``python build.py``）：

- ``./build.py config``：重新配置平台、模组与 silence 模式（更新 ``build/module_info.json``，将原有 ``sdkconfig`` 依次备份为 ``sdkconfig.old`` 或 ``sdkconfig.old.N``，并清空已通过归属校验的 ``build/`` 旧构建产物；即使所选参数与当前配置相同也会触发清理，请提前备份 ``build/factory/`` 中需保留的量产固件）。支持通过 ``--platform``、``--module``、``--silence`` 进行非交互配置（这三个选项同样适用于 ``install``，携带覆盖参数执行 ``install`` 时也会触发上述清理与备份；已有配置下不带覆盖参数的 ``install`` 会保留原配置与构建产物），例如：

  ::

    ./build.py config --platform {IDF_TARGET_PATH_NAME} --module {IDF_TARGET_COMPILE_MNAME} --silence 0

- ``./build.py info``：查看当前生效的配置、``module_config`` 路径以及本地 ``esp-idf`` 提交状态。
- ``./build.py --no-sync build``：跳过 Git 子模块检查与同步，适合离线环境或本地高频增量编译。
- ``./build.py -v build`` 或 ``./build.py --verbose build``：同时为 ``build.py`` 与 ``idf.py`` 开启详细输出。
