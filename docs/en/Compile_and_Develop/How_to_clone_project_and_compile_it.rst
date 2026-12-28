Compile ESP-AT Project Locally
==============================

{IDF_TARGET_COMPILE_MNAME: default="undefined", esp32="WROOM-32", esp32c2="ESP32C2-4MB", esp32c3="MINI-1", esp32c5="ESP32C5-4MB", esp32c6="ESP32C6-4MB", esp32c61="ESP32C61-4MB", esp32s2="MINI"}
{IDF_TARGET_PRODUCT_NAME: default="undefined", esp32="ESP32-WROOM-32", esp32c2="ESP8684-MINI-1 4MB", esp32c3="ESP32-C3-MINI-1", esp32c5="ESP32-C5-WROOM-1", esp32c6="ESP32-C6-MINI-1", esp32c61="ESP32-C61-WROOM-1", esp32s2="ESP32-S2-MINI"}
{IDF_TARGET_VER: default="6.1"}

:link_to_translation:`zh_CN:[中文]`

.. only:: esp32 or esp32c3 or esp32c5 or esp32c6 or esp32c61

  This document details how to build your own ESP-AT project locally and flash the generated firmware into your {IDF_TARGET_NAME}. It comes in handy when the :doc:`official released firmware <../AT_Binary_Lists/index>` cannot meet your needs, for example, to customize the :doc:`AT port pins <How_to_set_AT_port_pin>`, :doc:`Bluetooth LE services <How_to_customize_BLE_services>`, and :doc:`partitions <How_to_customize_partitions>`, and so on.

.. only:: esp32c2 or esp32s2

  This document details how to build your own ESP-AT project locally and flash the generated firmware into your {IDF_TARGET_NAME}. It comes in handy when the :doc:`official released firmware <../AT_Binary_Lists/index>` cannot meet your needs, for example, to customize the :doc:`AT port pins <How_to_set_AT_port_pin>` and :doc:`partitions <How_to_customize_partitions>`, and so on.

If you have difficulties in compiling ESP-AT project locally, or you only need to modify a small amount of code, we recommend that you use :doc:`Compile ESP-AT Project on the GitHub Webpage <How_to_build_project_with_web_page>`.

.. _esp-at-started-steps:

Detailed Steps
^^^^^^^^^^^^^^

Please follow the detailed steps below to set up your environment and build the project. **It is recommended that you develop the esp-at project on Linux system.**

* :ref:`esp-at-idf-prerequisites`
* :ref:`esp-at-get-at-sdk`
* :ref:`esp-at-install-env`
* :ref:`esp-at-hardware-connection`
* :ref:`esp-at-project-config`
* :ref:`esp-at-project-build`
* :ref:`esp-at-project-flash`
* :ref:`esp-at-project-advanced-usage`

.. _esp-at-idf-prerequisites:

Step 1. Get Started with ESP-IDF
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Get started with ESP-IDF before compiling an ESP-AT project, because ESP-AT is developed based on ESP-IDF.

Please follow `ESP-IDF v{IDF_TARGET_VER} Get Started <https://docs.espressif.com/projects/esp-idf/en/release-v{IDF_TARGET_VER}/{IDF_TARGET_PATH_NAME}/get-started/index.html>`_ guide, configure, build, flash onto the {IDF_TARGET_NAME} device of the ``hello_world`` example.

.. note::

  This step is not a must, but if you are a beginner, you are strongly recommended to complete it in order to familiarize yourself with ESP-IDF and ensure smooth proceeding with the following steps.

After you complete the ESP-IDF get started in the step above, now you can proceed to compile an ESP-AT project according to the following steps.

.. _esp-at-get-at-sdk:

Step 2. Get ESP-AT
^^^^^^^^^^^^^^^^^^

To compile an ESP-AT project, you need the software libraries provided by Espressif in the ESP-AT repository.

To get ESP-AT, navigate to your installation directory and clone the repository with ``git clone``, following instructions below specific to your operating system.

- Linux or macOS

  Make sure Git and Python 3.11 or later are installed.

  ::

    cd ~/esp
    git clone https://github.com/espressif/esp-at.git

- Windows

  You can use the `ESP-IDF Installation Manager (EIM) <https://dl.espressif.com/dl/eim/>`__ to install the base tools and open a terminal, or install Git and Python 3.11 or later directly and use PowerShell / CMD. ``build.py`` automatically sets up and uses an isolated ESP-IDF v{IDF_TARGET_VER} Python environment and toolchains, remaining compatible with EIM or other installed ESP-IDF versions while reusing any existing ``IDF_TOOLS_PATH`` cache.

  ::

    cd %userprofile%\esp
    git clone https://github.com/espressif/esp-at.git

If you are in China or regions with restricted GitHub access, ESP-AT may be cloned faster from the following mirror: ``git clone --filter=blob:none https://git.espressif.com.cn/espressif/esp-at.git``.

ESP-AT will be downloaded into ``~/esp/esp-at`` on Linux or macOS, or ``%userprofile%\esp\esp-at`` on Windows.

.. note::

    This guide uses the directory ``~/esp`` on Linux or macOS, or ``%userprofile%\esp`` on Windows as an installation folder for ESP-AT. You can use any directory, but you will need to adjust paths for the commands respectively. Keep in mind that ESP-AT does not support spaces in paths.

.. _esp-at-install-env:

Step 3. Install Environment
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Run the project tool ``install`` to install the environment. This tool will automatically install Python packages, ESP-IDF repository, and the compiler and tools used by ESP-IDF.

- Linux or macOS

  ::

    ./build.py install

- Windows

  ::

    python build.py install

Select the following configuration options for your {IDF_TARGET_NAME} if it is your first time.

  - Select the ``Platform name`` for your {IDF_TARGET_NAME}. For example, select ``PLATFORM_{IDF_TARGET_CFG_PREFIX}`` for {IDF_TARGET_NAME} series of products. ``Platform name`` is defined in :component_file:`factory_param_data.csv <customized_partitions/raw_data/factory_param/factory_param_data.csv>`.
  - Select the ``Module name`` for your {IDF_TARGET_NAME}. For example, select ``{IDF_TARGET_COMPILE_MNAME}`` for the {IDF_TARGET_PRODUCT_NAME} module. ``Module name`` is defined in :component_file:`factory_param_data.csv <customized_partitions/raw_data/factory_param/factory_param_data.csv>`.

  .. _esp-at_silence_mode_cfg:

  - Before selecting to enable or disable silence mode, please read the :doc:`documentation <../Compile_and_Develop/How_to_configure_silence_mode>` to understand silence mode. Generally, it should be disabled.
  - The above three option items will not appear if the file ``build/module_info.json`` exists. If you want to reconfigure the module information, run ``./build.py config`` (or ``python build.py config`` on Windows), or delete the file and re-run the command. Note that running ``config`` or running ``install`` with ``--platform`` / ``--module`` / ``--silence`` override options clears stale build artifacts in a verified ``build/`` directory (including factory binaries under ``build/factory/``) and backs up any existing ``sdkconfig`` to ``sdkconfig.old`` (or ``sdkconfig.old.N`` without overwriting older backups), even when the selected options match the previous configuration; copy out any binaries you want to keep beforehand. Running ``install`` without override options when ``build/module_info.json`` already exists preserves the existing configuration and build artifacts.

  .. only:: esp32

    For example, set ``Platform name`` to ``ESP32``, ``Module name`` to ``WROOM-32``, and enable silence mode as follows:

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

    For example, set ``Platform name`` to ``ESP32C2``, ``Module name`` to ``ESP32C2-4MB``, and disable silence mode as follows:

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

    For example, set ``Platform name`` to ``ESP32C3``, ``Module name`` to ``MINI-1``, and disable silence mode as follows:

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

    For example, set ``Platform name`` to ``ESP32C5``, ``Module name`` to ``ESP32C5-4MB``, and disable silence mode as follows:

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

    For example, set ``Platform name`` to ``ESP32C6``, ``Module name`` to ``ESP32C6-4MB``, and disable silence mode as follows:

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

    For example, set ``Platform name`` to ``ESP32C61``, ``Module name`` to ``ESP32C61-4MB``, and disable silence mode as follows:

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

    For example, set ``Platform name`` to ``ESP32S2``, ``Module name`` to ``MINI``, and disable silence mode as follows:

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

Step 4. Connect Your Device
^^^^^^^^^^^^^^^^^^^^^^^^^^^

Connect your {IDF_TARGET_NAME} device to the PC with a USB cable to download firmware and print log. See :doc:`../Get_Started/Hardware_connection` for more information. Note that you do not need to set up the "AT command/response" connection if you do not send AT commands and receive AT responses during the compiling process. You can change default port pins referring to :doc:`How_to_set_AT_port_pin`.

.. _esp-at-project-config:

Step 5. Configure
^^^^^^^^^^^^^^^^^

Run the project configuration utility ``menuconfig`` to configure.

- Linux or macOS

  ::

    ./build.py menuconfig

- Windows

  ::

    python build.py menuconfig

If the previous steps have been done correctly, the following menu pops up:

.. figure:: ../../_static/project-configuration.png
   :align: center
   :alt: Project configuration - Home window
   :figclass: align-center

   Project configuration - Home window

You are using this menu to set up project-specific configuration, e.g. changing AT port pins, enabling Classic Bluetooth function, etc. If you made no changes, it will run with the default configuration.

.. _esp-at-project-build:

Step 6. Build the Project
^^^^^^^^^^^^^^^^^^^^^^^^^

Build the project by running:

- Linux or macOS

  ::

    ./build.py build

- Windows

  ::

    python build.py build

If Bluetooth feature is enabled, the firmware size will be much larger. Please make sure it does not exceed the OTA partition size.

.. note::

  When compressed OTA is enabled (for example, where ``ota_1`` is sized only for the compressed OTA image), the build may print a warning such as ``Warning: 1/2 app partitions are too small for binary esp-at.bin ... Part 'ota_1' ... (overflow ...)``. As long as the compressed image (``build/custom_ota_binaries/esp-at.bin.xz.packed``) fits in ``ota_1`` and the uncompressed binary fits in ``ota_0``, this warning can be safely ignored.

After compiled, the combined factory bin will be created in ``build/factory``. See :doc:`esp-at_firmware_differences` for more information.

.. _esp-at-project-flash:

Step 7. Flash onto the Device
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Flash the firmware that you just compiled onto your {IDF_TARGET_NAME} by running:

- Linux or macOS

  ::

    ./build.py -p (PORT) flash

- Windows

  ::

    python build.py -p (PORT) flash

Note that you need to replace ``(PORT)`` with your {IDF_TARGET_NAME}'s serial port name. Or you can follow the printed instructions to download the bin files into flash. Note that you also need to replace the ``(PORT)``.

If the ESP-AT bin fails to boot and prints "ota data partition invalid", you should run ``python build.py erase_flash`` to erase the entire flash, and then reflash the AT firmware.

.. _esp-at-project-advanced-usage:

build.py Advanced Usage
^^^^^^^^^^^^^^^^^^^^^^^

The script ``build.py`` is based on `idf.py <https://docs.espressif.com/projects/esp-idf/en/release-v{IDF_TARGET_VER}/{IDF_TARGET_PATH_NAME}/api-guides/build-system.html#idf-py>`__, which means that all ``idf.py <cmd>`` features are included in ``build.py <cmd>``. Run the following command to view ``build.py`` help (once ESP-IDF is installed, run ``build.py --help-idf`` for full ``idf.py`` help or ``build.py <cmd> --help`` for a specific ``idf.py`` command).

- Linux or macOS

::

  ./build.py --help

- Windows

::

  python build.py --help

In addition to forwarding commands to ``idf.py``, ``build.py`` provides the following built-in commands and options (replace ``./build.py`` with ``python build.py`` on Windows):

- ``./build.py config``: Reconfigure the platform, module, and silence mode (updates ``build/module_info.json``, backs up any existing ``sdkconfig`` to ``sdkconfig.old`` or ``sdkconfig.old.N``, and clears stale build artifacts in a verified ``build/`` directory even when the selected options are unchanged; copy out any binaries under ``build/factory/`` you want to keep beforehand). Supports non-interactive configuration via ``--platform``, ``--module``, and ``--silence`` (these three options also work with ``install`` and trigger the same cleanup and backup when provided, whereas running ``install`` without override options preserves an existing configuration and build directory), for example:

  ::

    ./build.py config --platform {IDF_TARGET_PATH_NAME} --module {IDF_TARGET_COMPILE_MNAME} --silence 0

- ``./build.py info``: Display the active project configuration, ``module_config`` directory, and local ``esp-idf`` commit status.
- ``./build.py --no-sync build``: Skip Git submodule checks and synchronization for offline or fast incremental local builds.
- ``./build.py -v build`` or ``./build.py --verbose build``: Enable verbose output for both ``build.py`` and ``idf.py``.
