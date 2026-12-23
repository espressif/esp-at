.. _BLE-OTA-AT:

Bluetooth® Low Energy OTA AT 命令集
===================================

:link_to_translation:`en:[English]`

- :ref:`介绍 <cmd-ble-ota-intro>`
- :ref:`AT+BLEOTANAME <cmd-BLEOTANAME>`：查询/设置 Bluetooth LE OTA 设备名称
- :ref:`AT+BLEOTA <cmd-BLEOTA>`：初始化或反初始化 Bluetooth LE OTA

.. _cmd-ble-ota-intro:

介绍
------

.. only:: esp32c2

  .. important::
    默认固件中，只有 ESP32C2-2MB-BLE 和 ESP32C2-2MB-BLE-G2 固件开启了本页的 AT 命令。其他固件需要自行开启：请 :doc:`编译 ESP-AT 工程 <../Compile_and_Develop/How_to_clone_project_and_compile_it>`，在第五步配置工程里启用 ``Component config`` > ``AT`` > ``AT ble ota command support``。

    推荐 MTU size 为 247 或 491。默认 Preferred MTU 为 203 字节。如需使用更高 MTU，请在编译时设置 ``Component config`` > ``Bluetooth`` > ``NimBLE Options`` > ``Preferred MTU size in octets``，然后重新编译固件。Bluetooth LE 连接建立后，也可通过 :ref:`AT+BLECFGMTU <cmd-BMTU>` 触发 MTU 协商。

    完整的升级步骤、GATT 服务、对端 APP 操作顺序和数据包格式请参考 :doc:`../Compile_and_Develop/How_to_implement_BLE_OTA_update`。

.. only:: not esp32c2

  .. important::
    默认的 AT 固件不支持此页面下的 AT 命令。如果你需要 {IDF_TARGET_NAME} 支持 Bluetooth LE OTA 命令，请自行 :doc:`编译 ESP-AT 工程 <../Compile_and_Develop/How_to_clone_project_and_compile_it>`，在第五步配置工程里启用 ``Component config`` > ``AT`` > ``AT ble ota command support``。

    推荐 MTU size 为 247 或 491。

    .. only:: esp32 or esp32c3

        Bluetooth LE 连接建立后，可通过 :ref:`AT+BLECFGMTU <cmd-BMTU>` 设置 MTU。

    .. only:: esp32c5 or esp32c6 or esp32c61

        默认 Preferred MTU 为 203 字节。如需使用更高 MTU，请在编译时设置 ``Component config`` > ``Bluetooth`` > ``NimBLE Options`` > ``Preferred MTU size in octets``，然后重新编译固件。Bluetooth LE 连接建立后，也可通过 :ref:`AT+BLECFGMTU <cmd-BMTU>` 触发 MTU 协商。

    完整的升级步骤、GATT 服务、对端 APP 操作顺序和数据包格式请参考 :doc:`../Compile_and_Develop/How_to_implement_BLE_OTA_update`。

.. _cmd-BLEOTANAME:

:ref:`AT+BLEOTANAME <BLE-OTA-AT>`：查询/设置 Bluetooth LE OTA 设备名称
----------------------------------------------------------------------

查询命令
^^^^^^^^

**功能：**

查询 Bluetooth LE OTA 设备名称

**命令：**

::

    AT+BLEOTANAME?

**响应：**

::

    +BLEOTANAME:<device_name>
    OK

设置命令
^^^^^^^^

**功能：**

设置 Bluetooth LE OTA 设备名称

**命令：**

::

    AT+BLEOTANAME=<device_name>

**响应：**

::

    OK

参数
^^^^

- **<device_name>**：Bluetooth LE OTA 设备名称，最大长度：26 字节，默认名称为 ``ESP-C919``。

说明
^^^^

- 如需设置 Bluetooth LE OTA 设备名称，请在运行 :ref:`AT+BLEOTA=1 <cmd-BLEOTA>` 命令前设置，否则将使用默认名称 ``ESP-C919``。
- 若 :ref:`AT+SYSSTORE=1 <cmd-SYSSTORE>`，配置更改将保存在 NVS 区。

示例
^^^^

::

    AT+BLEOTANAME="NAME"
    AT+BLEOTANAME?

.. _cmd-BLEOTA:

:ref:`AT+BLEOTA <BLE-OTA-AT>`：初始化或反初始化 Bluetooth LE OTA
----------------------------------------------------------------

查询命令
^^^^^^^^

**功能：**

查询 Bluetooth LE OTA 初始化状态

**命令：**

::

    AT+BLEOTA?

**响应：**

若 Bluetooth LE OTA 未初始化，则返回：

::

    +BLEOTA:0

    OK

若 Bluetooth LE OTA 已初始化，则返回：

::

    +BLEOTA:1

    OK

设置命令
^^^^^^^^

**功能：**

初始化或反初始化 Bluetooth LE OTA

**命令：**

::

    AT+BLEOTA=<init>

**响应：**

::

    OK

参数
^^^^

- **<init>**：

  - 0: 反初始化 Bluetooth LE OTA；
  - 1: 初始化 Bluetooth LE OTA。

说明
^^^^

- 如需设置 Bluetooth LE OTA 设备名称，请在运行本命令初始化前执行 :ref:`AT+BLEOTANAME <cmd-BLEOTANAME>` 命令。
- 初始化成功后，设备会自动开启广播，等待对端 APP 连接，然后从对端 APP 接收 OTA 固件。主广播包携带设备名称，OTA 服务 UUID（``0x8018``）和厂商自定义数据携带在扫描响应包中。若对端按 OTA 服务 UUID 或厂商自定义数据过滤设备，请使用主动扫描。
- 固件传输完成并校验通过后，设备会自动重启。
- 请参考 :doc:`../Compile_and_Develop/How_to_implement_BLE_OTA_update` 获取 GATT 服务、对端 APP 操作顺序和数据包格式说明。

示例
^^^^

::

    AT+BLEOTANAME="NAME"
    AT+BLEOTA=1
