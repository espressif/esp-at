.. _BLE-OTA-AT:

Bluetooth® Low Energy OTA AT Commands
=====================================

:link_to_translation:`zh_CN:[中文]`

- :ref:`Introduction <cmd-ble-ota-intro>`
- :ref:`AT+BLEOTANAME <cmd-BLEOTANAME>`: Query or set Bluetooth LE OTA device name.
- :ref:`AT+BLEOTA <cmd-BLEOTA>`: Initialize or deinitialize Bluetooth LE OTA.

.. _cmd-ble-ota-intro:

Introduction
------------

.. only:: esp32c2

  .. important::
    Only the default ESP32C2-2MB-BLE and ESP32C2-2MB-BLE-G2 firmware supports the AT commands listed on this page. For other firmware, compile the ESP-AT project by following the steps in :doc:`Compile ESP-AT Project Locally <../Compile_and_Develop/How_to_clone_project_and_compile_it>`. In step 5 of the project configuration, enable ``Component config`` > ``AT`` > ``AT ble ota command support``.

    The recommended MTU size is 247 or 491. The default preferred MTU is 203 bytes. To use a higher MTU, set ``Component config`` > ``Bluetooth`` > ``NimBLE Options`` > ``Preferred MTU size in octets`` at compile time, then rebuild the firmware. After a Bluetooth LE connection is established, you can trigger MTU negotiation with :ref:`AT+BLECFGMTU <cmd-BMTU>`.

    For the complete upgrade procedure, GATT services, peer APP sequence, and data packet format, please refer to :doc:`../Compile_and_Develop/How_to_implement_BLE_OTA_update`.

.. only:: not esp32c2

  .. important::
    The default AT firmware does not support the AT commands listed on this page. If you need {IDF_TARGET_NAME} to support Bluetooth LE OTA commands, you can compile the ESP-AT project by following the steps in :doc:`Compile ESP-AT Project Locally <../Compile_and_Develop/How_to_clone_project_and_compile_it>`. In step 5 of the project configuration, enable ``Component config`` > ``AT`` > ``AT ble ota command support``.

    The recommended MTU size is 247 or 491.

    .. only:: esp32 or esp32c3

        After a Bluetooth LE connection is established, set the MTU with :ref:`AT+BLECFGMTU <cmd-BMTU>`.

    .. only:: esp32c5 or esp32c6 or esp32c61

        The default preferred MTU is 203 bytes. To use a higher MTU, set ``Component config`` > ``Bluetooth`` > ``NimBLE Options`` > ``Preferred MTU size in octets`` at compile time, then rebuild the firmware. After a Bluetooth LE connection is established, you can trigger MTU negotiation with :ref:`AT+BLECFGMTU <cmd-BMTU>`.

    For the complete upgrade procedure, GATT services, peer APP sequence, and data packet format, please refer to :doc:`../Compile_and_Develop/How_to_implement_BLE_OTA_update`.

.. _cmd-BLEOTANAME:

:ref:`AT+BLEOTANAME <BLE-OTA-AT>`: Query or Set Bluetooth LE OTA Device Name
----------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the Bluetooth LE OTA device name.

**Command:**

::

    AT+BLEOTANAME?

**Response:**

::

    +BLEOTANAME:<device_name>
    OK

Set Command
^^^^^^^^^^^

**Function:**

Set the Bluetooth LE OTA device name.

**Command:**

::

    AT+BLEOTANAME=<device_name>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<device_name>**: Bluetooth LE OTA device name. Maximum length: 26 bytes. The default name is ``ESP-C919``.

Notes
^^^^^

- If you need to set the Bluetooth LE OTA device name, please set it before running :ref:`AT+BLEOTA=1 <cmd-BLEOTA>`. Otherwise, it will use the default name ``ESP-C919``.
- The configuration changes will be saved in the NVS partition if :ref:`AT+SYSSTORE=1 <cmd-SYSSTORE>`.

Example
^^^^^^^^

::

    AT+BLEOTANAME="NAME"
    AT+BLEOTANAME?

.. _cmd-BLEOTA:

:ref:`AT+BLEOTA <BLE-OTA-AT>`: Initialize or Deinitialize Bluetooth LE OTA
--------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the Bluetooth LE OTA initialization status.

**Command:**

::

    AT+BLEOTA?

**Response:**

If Bluetooth LE OTA is not initialized, the response is:

::

    +BLEOTA:0

    OK

If Bluetooth LE OTA is initialized, the response is:

::

    +BLEOTA:1

    OK

Set Command
^^^^^^^^^^^

**Function:**

Initialize or deinitialize Bluetooth LE OTA.

**Command:**

::

    AT+BLEOTA=<init>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<init>**:

  - 0: Deinitialize Bluetooth LE OTA;
  - 1: Initialize Bluetooth LE OTA.

Notes
^^^^^

- If you need to set the Bluetooth LE OTA device name, please execute the :ref:`AT+BLEOTANAME <cmd-BLEOTANAME>` command before initializing with this command.
- After successful initialization, the device automatically starts advertising, waits for the peer APP to connect, and then receives the OTA firmware from the peer APP. The primary advertising packet carries the device name, while the OTA service UUID (``0x8018``) and manufacturer-specific data are carried in the scan response packet. If the peer filters devices by the OTA service UUID or manufacturer-specific data, use active scanning.
- After the firmware has been transferred and verified, the device automatically restarts.
- Please refer to :doc:`../Compile_and_Develop/How_to_implement_BLE_OTA_update` for the GATT services, peer APP sequence, and data packet format.

Example
^^^^^^^^

::

    AT+BLEOTANAME="NAME"
    AT+BLEOTA=1
