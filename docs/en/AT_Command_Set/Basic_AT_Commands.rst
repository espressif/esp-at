.. _Basic-AT:

Basic AT Commands
=================

{IDF_TARGET_SOC_UART_BITRATE_MAX: default="5000000", esp32c2="2500000"}

:link_to_translation:`zh_CN:[中文]`

.. list::

  - :ref:`Introduction <cmd-basic-intro>`
  - :ref:`AT <cmd-AT>`: Test AT startup.
  - :ref:`AT+RST <cmd-RST>`: Restart a module.
  - :ref:`AT+GMR <cmd-GMR>`: Check version information.
  - :ref:`AT+CMD <cmd-cmd>`: List all AT commands and types supported in current firmware.
  - :ref:`AT+GSLP <cmd-GSLP>`: Enter Deep-sleep mode.
  - :ref:`ATE <cmd-ATE>`: Configure AT commands echoing.
  - :ref:`AT+RESTORE <cmd-RESTORE>`: Restore factory default settings of the module.
  - :ref:`AT+SAVETRANSLINK <cmd-SAVET>`: Set whether to enter Network or Bluetooth :term:`Passthrough Mode` on power-up.
  - :ref:`AT+TRANSINTVL <cmd-TRANSINTVL>`: Set the data transmission interval in the :term:`Passthrough Mode`.
  - :ref:`AT+UART_CUR <cmd-UARTC>`: Current UART configuration, not saved in flash.
  - :ref:`AT+UART_DEF <cmd-UARTD>`: Default UART configuration, saved in flash.
  - :ref:`AT+SLEEP <cmd-SLEEP>`: Set the sleep mode.
  - :ref:`AT+SYSRAM <cmd-SYSRAM>`: Query the heap memory status.
  - :ref:`AT+SYSMSG <cmd-SYSMSG>`: Query or set System Prompt Information.
  - :ref:`AT+SYSMSGFILTER <cmd-SYSMSGFILTER>`: Enable or disable the :term:`system message` filter.
  - :ref:`AT+SYSMSGFILTERCFG <cmd-SYSMSGFILTERCFG>`: Query or set the :term:`system message` filters.
  - :ref:`AT+SYSFLASH <cmd-SYSFLASH>`: Query or set User Partitions in Flash.
  - :ref:`AT+SYSMFG <cmd-SYSMFG>`: Query or set :term:`manufacturing nvs` User Partitions.
  - :ref:`AT+RFPOWER <cmd-RFPOWER>`: Query or set RF TX Power.
  - :ref:`AT+RFCAL <cmd-RFCAL>`: RF full calibration.
  - :ref:`AT+SYSROLLBACK <cmd-SYSROLLBACK>`: Roll back to the previous firmware.
  - :ref:`AT+SYSTIMESTAMP <cmd-SETTIME>`: Query or set local time stamp.
  - :ref:`AT+SYSLOG <cmd-SYSLOG>`: Enable or disable the AT error code prompt.
  - :ref:`AT+SLEEPWKCFG <cmd-WKCFG>`: Query or set the light-sleep wakeup source and awake GPIO.
  - :ref:`AT+SYSSTORE <cmd-SYSSTORE>`: Query or set parameter store mode.
  - :ref:`AT+SYSREG <cmd-SYSREG>`: Read or write the register.
  :esp32c3: - :ref:`AT+SYSTEMP <cmd-SYSTEMP>`: Read the internal chip Celsius temperature value.

.. _cmd-basic-intro:

Introduction
------------

.. important::
  The default AT firmware supports all the AT commands mentioned on this page.

.. _cmd-AT:

:ref:`AT <Basic-AT>`: Test AT Startup
------------------------------------------

Execute Command
^^^^^^^^^^^^^^^

**Command:**

::

    AT

**Response:**

::

    OK

.. _cmd-RST:

:ref:`AT+RST <Basic-AT>`: Restart a Module
-------------------------------------------------

Execute Command
^^^^^^^^^^^^^^^

**Command:**

::

    AT+RST

**Response:**

::

    OK

.. only:: esp32c2 or esp32c3

    Set Command
    ^^^^^^^^^^^

    **Command:**

    ::

        AT+RST=<mode>

    **Response:**

    ::

        OK

    Parameter
    ^^^^^^^^^^

    - **<mode>**:

      - 0: Restart {IDF_TARGET_NAME} and the chip enters normal running mode.
      - 1: Restart {IDF_TARGET_NAME} and the chip enters firmware downloading mode.

    Note
    ^^^^^

    - If you want to achieve the firmware download, you could send this set command to let {IDF_TARGET_NAME} enter the download mode, so that you can save Boot pins on the hardware.

.. _cmd-GMR:

:ref:`AT+GMR <Basic-AT>`: Check Version Information
--------------------------------------------------------

Execute Command
^^^^^^^^^^^^^^^

**Command:**

::

    AT+GMR

**Response:**

::

    <AT version info>
    <SDK version info>
    <compile time>
    Bin version:<Bin version>(<module_name>)

    OK

Parameters
^^^^^^^^^^

- **<AT version info>**: information about the esp-at core library version, which is under the directory: ``esp-at/components/at/lib/``. Code is closed source, no plan to open.
- **<SDK version info>**: information about the esp-at platform sdk version, which is defined in file: ``esp-at/module_config/module_{platform}_default/IDF_VERSION``
- **<compile time>**: the time to compile the firmware.
- **<Bin version>**: esp-at firmware version. Version information can be modified in menuconfig. ``python build.py menuconfig`` > ``Application manager`` > ``Project version``. Maximum length: 32 bytes.
- **<module_name>**: the module name, which is defined in file: ``esp-at/components/customized_partitions/raw_data/factory_param/factory_param_data.csv``.

Note
^^^^^

- If you have any issues on esp-at firmware, please provide ``AT+GMR`` version information firstly.

Example
^^^^^^^^

::

    AT+GMR
    AT version:2.2.0.0-dev(ca41ec4 - {IDF_TARGET_NAME} - Sep 16 2020 11:28:17)
    SDK version:v4.0.1-193-ge7ac221b4
    compile time(98b95fc):Oct 29 2020 11:23:25
    Bin version:2.1.0(MINI-1)

    OK

.. _cmd-CMD:

:ref:`AT+CMD <Basic-AT>`: List all AT commands and types supported in current firmware
--------------------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Command:**

::

    AT+CMD?

**Response:**

::

    +CMD:<index>,<"AT command name">,<support test command>,<support query command>,<support set command>,<support execute command>

    OK

Parameters
^^^^^^^^^^

- **<index>**: AT command sequence number.
- **<"AT command name">**: AT command name.
- **<support test command>**: 0 means not supported, 1 means supported.
- **<support query command>**: 0 means not supported, 1 means supported.
- **<support set command>**: 0 means not supported, 1 means supported.
- **<support execute command>**: 0 means not supported, 1 means supported.

.. _cmd-GSLP:

:ref:`AT+GSLP <Basic-AT>`: Enter Deep-sleep Mode
-----------------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+GSLP=<time>

**Response:**

::

    <time>

    OK

Parameter
^^^^^^^^^^

- **<time>**: The duration when the device stays in Deep-sleep. Unit: millisecond. When the time is up, the device automatically wakes up, calls Deep-sleep wake stub, and then proceeds to load the application.

  .. list::

    :not esp32c6: - 0 means restarting right now
    :esp32c6: - The minimum Deep-sleep time is 5 milliseconds
    - The maximum Deep-sleep time is about 28.8 days (2 :sup:`31`-1 milliseconds)

Notes
^^^^^^

- The theoretical and actual time of Deep-sleep may be different due to external factors.

.. _cmd-ATE:

:ref:`ATE <Basic-AT>`: Configure AT Commands Echoing
-----------------------------------------------------

Execute Command
^^^^^^^^^^^^^^^

**Command:**

::

    ATE0

or

::

    ATE1

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **ATE0**: Switch echo off.
- **ATE1**: Switch echo on.

.. _cmd-RESTORE:

:ref:`AT+RESTORE <Basic-AT>`: Restore Factory Default Settings
-----------------------------------------------------------------------

Execute Command
^^^^^^^^^^^^^^^

**Command:**

::

    AT+RESTORE

**Response:**

::

    OK

Notes
^^^^^

- The execution of this command will restore all parameters saved in flash to factory default settings of the module.
- The device will be restarted when this command is executed.

.. _cmd-SAVET:

:ref:`AT+SAVETRANSLINK <Basic-AT>`: Set Whether to Enter Network or Bluetooth LE :term:`Passthrough Mode` on Power-up
----------------------------------------------------------------------------------------------------------------------

.. list::

    * :ref:`savetrans-tcpssl-client`
    * :ref:`savetrans-tcpssl-server`
    * :ref:`savetrans-udp`
    :not esp32s2: * :ref:`savetrans-ble`

.. _savetrans-tcpssl-client:

Set Whether to Enter TCP/SSL Client :term:`Passthrough Mode` on Power-up
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Set Command
""""""""""""""

**Command:**

::

    AT+SAVETRANSLINK=<mode>,<"remote host">,<remote port>[,<"type">,<keep_alive>]

**Response:**

::

    OK

Parameters
""""""""""""""

- **<mode>**:

   - 0: {IDF_TARGET_NAME} will NOT enter TCP/SSL client :term:`Passthrough Mode` on power-up.
   - 1: {IDF_TARGET_NAME} will enter TCP/SSL client :term:`Passthrough Mode` on power-up.

- **<"remote host">**: IPv4 address, IPv6 address, or domain name of remote host. The maximum length is 64 bytes.
- **<remote port>**: the remote port number.
- **<"type">**: string parameter showing the type of transmission: "TCP", "TCPv6", "SSL", or "SSLv6". Default: "TCP".
- **<keep_alive>**: It configures the `SO_KEEPALIVE <https://man7.org/linux/man-pages/man7/socket.7.html#SO_KEEPALIVE>`__ option for socket. Unit: second.

   - Range: [0,7200].

     - 0: Disable keep-alive function (default).
     - 1 ~ 7200: Enable keep-alive function. `TCP_KEEPIDLE <https://man7.org/linux/man-pages/man7/tcp.7.html#TCP_KEEPIDLE>`_ value is **<keep_alive>**, `TCP_KEEPINTVL <https://man7.org/linux/man-pages/man7/tcp.7.html#TCP_KEEPINTVL>`_ value is 1, and `TCP_KEEPCNT <https://man7.org/linux/man-pages/man7/tcp.7.html#TCP_KEEPCNT>`_ value is 3.

   - This parameter of this command is the same as the ``<keep_alive>`` parameter of :ref:`AT+CIPTCPOPT <cmd-TCPOPT>` command. It always takes the value set later by either of the two commands. If it is omitted or not set, the last configured value is used by default.

Notes
"""""""

- This command will save the :term:`Passthrough Mode` configuration in the NVS partition. If ``<mode>`` is set to 1, {IDF_TARGET_NAME} will enter the :term:`Passthrough Mode` in the next power on. The configuration will take effect after {IDF_TARGET_NAME} reboots.

Example
""""""""

::

    AT+SAVETRANSLINK=1,"192.168.6.110",1002,"TCP"
    AT+SAVETRANSLINK=1,"www.baidu.com",443,"SSL"
    AT+SAVETRANSLINK=1,"240e:3a1:2070:11c0:55ce:4e19:9649:b75",8080,"TCPv6"
    AT+SAVETRANSLINK=1,"240e:3a1:2070:11c0:55ce:4e19:9649:b75",8080,"SSLv6"

.. _savetrans-tcpssl-server:

Set Whether to Enter TCP/SSL Server :term:`Passthrough Mode` on Power-up
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Set Command
""""""""""""""

**Command:**

::

    AT+SAVETRANSLINK=<mode>[,<port>][,<"type">][,<CA enable>][,<netif>]

**Response:**

::

    OK

Parameters
""""""""""""""

- **<mode>**:

   - 0: {IDF_TARGET_NAME} will NOT enter TCP/SSL server :term:`Passthrough Mode` on power-up.
   - 3: {IDF_TARGET_NAME} will enter TCP/SSL server :term:`Passthrough Mode` on power-up.

- **<port>**: The port that the server listens to. Default: 333.
- **<"type">**: Server type: "TCP", "TCPv6", "SSL", or "SSLv6". Default: "TCP".
- **<CA enable>**: This parameter is only valid when ``<type>`` is "SSL" or "SSLv6".

   - 0: Do not use CA certificate.
   - 1: Use CA certificate.

- **<netif>**: Specifies the network interface for the server to listen on. Default: 0.

  .. list::

    - 0: All network interfaces
    - 1: Wi-Fi Station interface
    - 2: Wi-Fi SoftAP interface
    :esp32: - 3: Ethernet interface

Notes
"""""""

- This command will save the :term:`Passthrough Mode` configuration in the NVS partition. If ``<mode>`` is set to 3, {IDF_TARGET_NAME} will enter the :term:`Passthrough Mode` in the next power on. The configuration will take effect after {IDF_TARGET_NAME} reboots.
- When {IDF_TARGET_NAME} works as a Wi-Fi Station, please configure the Wi-Fi connection information in advance and enable the reconnection mechanism; when it works as a SoftAP, please configure the SoftAP parameters in advance to ensure it can work normally after power-on.
- In the TCP/SSL server passthrough mode, only a single passthrough connection is supported: once a client establishes a passthrough connection, the server will enter passthrough mode and reject subsequent passthrough connection requests.
- When the underlying network interface (netif) is stopped or disconnected, existing connections will be closed, and the server will return to listening state, ready to accept new normal connections.
- After exiting passthrough mode, the TCP/SSL server will continue running, but in normal (non-passthrough) mode with a maximum of 1 concurrent connection.

Example
"""""""""

::

    // Set Wi-Fi SoftAP information, SSID is esp-ap-001, no password, channel 11, open encryption, maximum 3 connections
    AT+CWSAP="esp-ap-001","",11,0,3

    // Set to enter TCP server passthrough mode on power-up, listening on port 1002
    AT+SAVETRANSLINK=3,1002,"TCP",2

    // Restart the module
    AT+RST

    // PC connects to esp-ap-001 and uses a TCP client tool to connect to {IDF_TARGET_NAME}'s port 1002
    nc 192.168.4.1 1002

    // Transmit data in passthrough mode

.. _savetrans-udp:

Set Whether to Enter UDP :term:`Passthrough Mode` on Power-up
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Set Command
""""""""""""""

**Command:**

::

    AT+SAVETRANSLINK=<mode>,<"remote host">,<remote port>,[<"type">,<local port>]

**Response:**

::

    OK

Parameters
""""""""""""""

- **<mode>**:

   - 0: {IDF_TARGET_NAME} will NOT enter UDP :term:`Passthrough Mode` on power-up.
   - 1: {IDF_TARGET_NAME} will enter UDP :term:`Passthrough Mode` on power-up.

- **<"remote host">**: IPv4 address, IPv6 address, or domain name of remote host. The maximum length is 64 bytes.
- **<remote port>**: the remote port number.
- **<"type">**: string parameter showing the type of transmission: "UDP" or "UDPv6".
- **<local port>**: local port when UDP passthrough is enabled on power-up.

Notes
"""""""

- This command will save the :term:`Passthrough Mode` configuration in the NVS partition. If ``<mode>`` is set to 1, {IDF_TARGET_NAME} will enter the :term:`Passthrough Mode` in the next power on. The configuration will take effect after {IDF_TARGET_NAME} reboots.

- To establish an UDP transmission based on an IPv6 network, do as follows:

  - Make sure that the AP supports IPv6
  - Set :ref:`AT+CIPV6=1 <cmd-IPV6>`
  - Obtain an IPv6 address through the :ref:`AT+CWJAP <cmd-JAP>` command
  - (Optional) Check whether {IDF_TARGET_NAME} has obtained an IPv6 address using the :ref:`AT+CIPSTA? <cmd-IPSTA>` command

Example
"""""""""

::

    AT+SAVETRANSLINK=1,"192.168.6.110",1002,"UDP",1005
    AT+SAVETRANSLINK=1,"240e:3a1:2070:11c0:55ce:4e19:9649:b75",8081,"UDPv6",1005

.. only:: not esp32s2

    .. _savetrans-ble:

    Set Whether to Enter Bluetooth LE :term:`Passthrough Mode` on Power-up
    ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

    Set Command
    """"""""""""""

    **Command:**

    ::

        AT+SAVETRANSLINK=<mode>,<role>,<tx_srv>,<tx_char>,<rx_srv>,<rx_char>,<"peer_addr">

    **Response:**

    ::

        OK

    Parameters
    """"""""""""""

    - **<mode>**:

        - 0: {IDF_TARGET_NAME} will NOT enter BLE :term:`Passthrough Mode` on power-up.
        - 2: {IDF_TARGET_NAME} will enter BLE :term:`Passthrough Mode` on power-up.

    - **<role>**:

        - 1: client role.
        - 2: server role.

    - **<tx_srv>**: tx service's index. It can be queried with command :ref:`AT+BLEGATTCPRIMSRV <cmd-GCPRIMSRV>`\=<conn_index> if AT works as GATTC role or with command :ref:`AT+BLEGATTSSRV? <cmd-GSSRV>` if AT works as GATTS role.
    - **<tx_char>**: tx characteristic's index. It can be queried with command :ref:`AT+BLEGATTCCHAR <cmd-GCCHAR>`\=<conn_index>,<srv_index> if AT works as GATTC role or with command :ref:`AT+BLEGATTSCHAR? <cmd-GSCHAR>` if AT works as GATTS role.
    - **<rx_srv>**: rx service's index. It can be queried with command :ref:`AT+BLEGATTCPRIMSRV <cmd-GCPRIMSRV>`\=<conn_index> if AT works as GATTC role or with command :ref:`AT+BLEGATTSSRV? <cmd-GSSRV>` if AT works as GATTS role.
    - **<rx_char>**: rx characteristic's index. It can be queried with command :ref:`AT+BLEGATTCCHAR <cmd-GCCHAR>`\=<conn_index>,<srv_index> if AT works as GATTC role or with command :ref:`AT+BLEGATTSCHAR? <cmd-GSCHAR>` if AT works as GATTS role.
    - **<"peer_addr">**: remote Bluetooth LE address.

    Notes
    """""""

    - This command will save the BLE :term:`Passthrough Mode` configuration in the NVS partition. If ``<mode>`` is set to 2, {IDF_TARGET_NAME} will enter the Bluetooth LE :term:`Passthrough Mode` in the next power on. The configuration will take effect after {IDF_TARGET_NAME} reboots.

    Example
    """""""""

    ::

        AT+SAVETRANSLINK=2,2,1,7,1,5,"26:a2:11:22:33:88"

    .. _cmd-TRANSINTVL:

.. only:: esp32s2

    .. _cmd-TRANSINTVL:

:ref:`AT+TRANSINTVL <Basic-AT>`: Set the Data Transmission Interval in Passthrough Mode
---------------------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Command:**

::

    AT+TRANSINTVL?

**Response:**

::

    +TRANSINTVL:<interval>

    OK

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+TRANSINTVL=<interval>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<interval>**: Data transmission interval. Unit: milliseconds. Default value: 20. Range: [0,1000].

Note
^^^^^

- In passthrough mode, if the data received by {IDF_TARGET_NAME} reaches or exceeds 2920 bytes, the data will be immediately sent in chunks of 2920 bytes. Otherwise, it will wait for ``<interval>`` milliseconds before being sent.
- To optimize data transmission in cases where the data size is small and the data transmission interval is short, adjusting ``<interval>`` can be useful. A smaller ``<interval>`` reduces the delay in sending data to the protocol stack, but this may increase the number of times the protocol stack sends data to the network, thereby potentially decreasing the throughput performance to some extent.

Example
^^^^^^^^

::

    // Set to send immediately upon receiving data
    AT+TRANSINTVL=0

.. _cmd-UARTC:

:ref:`AT+UART_CUR <Basic-AT>`: Current UART Configuration, Not Saved in Flash
----------------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Command:**

::

    AT+UART_CUR?

**Response:**

::

    +UART_CUR:<baudrate>,<databits>,<stopbits>,<parity>,<flow control>

    OK

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+UART_CUR=<baudrate>,<databits>,<stopbits>,<parity>,<flow control>

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<baudrate>**: UART baud rate

   - For {IDF_TARGET_NAME} devices, the supported range is 80 ~ {IDF_TARGET_SOC_UART_BITRATE_MAX}.

- **<databits>**: data bits

   - 5: 5-bit data
   - 6: 6-bit data
   - 7: 7-bit data
   - 8: 8-bit data

- **<stopbits>**: stop bits

   - 1: 1-bit stop bit
   - 2: 1.5-bit stop bit
   - 3: 2-bit stop bit

- **<parity>**: parity bit

   - 0: None
   - 1: Odd
   - 2: Even

- **<flow control>**: flow control

   - 0: Flow control is not enabled.
   - 1: Enable RTS.
   - 2: Enable CTS.
   - 3: Enable both RTS and CTS.

Notes
^^^^^

- The Query Command will return actual values of UART configuration parameters, which may have minor differences from the set value because of the clock division.
- The configuration changes will NOT be saved in flash.
- To use hardware flow control, you need to connect CTS/RTS pins of your {IDF_TARGET_NAME}. For more details, please refer to :doc:`../Get_Started/Hardware_connection` or ``components/customized_partitions/raw_data/factory_param/factory_param_data.csv``.

Example
^^^^^^^^

::

    AT+UART_CUR=115200,8,1,0,3

.. _cmd-UARTD:

:ref:`AT+UART_DEF <Basic-AT>`: Default UART Configuration, Saved in Flash
------------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Command:**

::

    AT+UART_DEF?

**Response:**

::

    +UART_DEF:<baudrate>,<databits>,<stopbits>,<parity>,<flow control>

    OK

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+UART_DEF=<baudrate>,<databits>,<stopbits>,<parity>,<flow control>

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<baudrate>**: UART baud rate

   - For {IDF_TARGET_NAME} devices, the supported range is 80 ~ {IDF_TARGET_SOC_UART_BITRATE_MAX}.

- **<databits>**: data bits

   - 5: 5-bit data
   - 6: 6-bit data
   - 7: 7-bit data
   - 8: 8-bit data

- **<stopbits>**: stop bits

   - 1: 1-bit stop bit
   - 2: 1.5-bit stop bit
   - 3: 2-bit stop bit

- **<parity>**: parity bit

   - 0: None
   - 1: Odd
   - 2: Even

- **<flow control>**: flow control

   - 0: Flow control is not enabled.
   - 1: Enable RTS.
   - 2: Enable CTS.
   - 3: Enable both RTS and CTS.

Notes
^^^^^

- The configuration changes will be saved in the NVS partition, and will still be valid when the chip is powered on again.
- To use hardware flow control, you need to connect CTS/RTS pins of your {IDF_TARGET_NAME}. For more details, please refer to :doc:`../Get_Started/Hardware_connection` or ``components/customized_partitions/raw_data/factory_param/factory_param_data.csv``.

Example
^^^^^^^^

::

    AT+UART_DEF=115200,8,1,0,3

.. _cmd-SLEEP:

:ref:`AT+SLEEP <Basic-AT>`: Set the Sleep Mode
---------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Command:**

::

    AT+SLEEP?

**Response:**

::

    +SLEEP:<sleep mode>

    OK

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+SLEEP=<sleep mode>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<sleep mode>**:

   - 0: Disable the sleep mode.

   - 1: Wi-Fi Modem-sleep mode. The RF module will be periodically closed according to the AP's ``DTIM``. This setting only takes effect when Wi-Fi mode is Station; in the Null Wi-Fi mode, the setting is allowed but will not take effect (for compatibility with older AT firmware); in other cases, it cannot be set.

   - 2: Light-sleep mode. This parameter cannot be set when the Wi-Fi mode is SoftAP or Station+SoftAP.

     - Null Wi-Fi mode.

       - CPU will automatically sleep and RF will be closed.

     - Only Wi-Fi mode.

       - CPU will automatically sleep and RF will be periodically closed according to ``listen interval`` set by :ref:`AT+CWJAP <cmd-JAP>` or :ref:`AT+CWCONFIG <cmd-CWCONFIG>`.

    .. only:: not esp32s2

        - Only Bluetooth mode.

            - When Bluetooth LE is advertising, CPU will automatically sleep and RF will be periodically closed according to advertising interval of Bluetooth.
            - When Bluetooth LE is connected, CPU will automatically sleep and RF will be periodically closed according to connection interval of Bluetooth.

        - Wi-Fi and Bluetooth coexistence mode.

            - CPU will automatically sleep and RF will be periodically closed according to power management module.

   - 3: Wi-Fi Modem-sleep listen interval mode. The RF module will be periodically closed according to ``listen interval`` set by :ref:`AT+CWJAP <cmd-JAP>` or :ref:`AT+CWCONFIG <cmd-CWCONFIG>`. This setting only takes effect when Wi-Fi mode is Station; in the Null Wi-Fi mode, the setting is allowed but will not take effect (for compatibility with older AT firmware); in other cases, it cannot be set.

Note
^^^^^

.. list::

    - Before setting the Light-sleep mode, it is recommended to set the wakeup source in advance through the command :ref:`AT+SLEEPWKCFG <cmd-WKCFG>`, otherwise {IDF_TARGET_NAME} can't wake up and will always be in sleep mode.
    - After setting the Light-sleep mode, if the Light-sleep wakeup condition is not met, {IDF_TARGET_NAME} will automatically enter the sleep mode. When the Light-sleep wakeup condition is met, {IDF_TARGET_NAME} will automatically wake up from sleep mode.
    :not esp32s2: - In only BLE mode, only BLE Light-sleep and BLE Modem-sleep modes are available. Use the ``AT+SLEEP=2`` command to enable BLE Light-sleep, and use the ``AT+SLEEP=0`` command to enable BLE Modem-sleep.
    :not esp32s2: - For Light-sleep mode in BLE mode, users must ensure external 32KHz crystal oscillator, otherwise the Light-sleep mode will work in Modem-sleep mode.
    - For more examples, please refer to :doc:`../AT_Command_Examples/sleep_at_examples`.

Example
^^^^^^^^

::

    AT+SLEEP=0

.. _cmd-SYSRAM:

:ref:`AT+SYSRAM <Basic-AT>`: Query the Heap Memory Status
---------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Command:**

::

    AT+SYSRAM?

**Response:**

::

    +SYSRAM:<remaining RAM size>,<minimum heap size>
    OK

Parameters
^^^^^^^^^^

- **<remaining RAM size>**: Current available heap size. Unit: byte. When there is a memory leak, this value will gradually decrease.
- **<minimum heap size>**: Minimum available heap size recorded since the {IDF_TARGET_NAME} was powered on. Unit: byte. When this value is less than or close to 10 KB, the Wi-Fi and BLE functions of {IDF_TARGET_NAME} may be affected. This value only updates when a new, lower minimum is detected; it never increases.

Note
^^^^

- When ``<minimum heap size>`` is less than or close to 10 KB, or you see logs like ``alloc failed, size:<requested_size>, caps:<requested_caps>`` on the :term:`AT log port`, consider optimizing memory:

  - Disable unnecessary AT features under ``python build.py menuconfig`` > ``Component config`` > ``AT``.
  - Refer to the `Minimizing RAM Usage <https://docs.espressif.com/projects/esp-idf/en/latest/{IDF_TARGET_PATH_NAME}/api-guides/performance/ram-usage.html>`_ documentation for relevant methods.

Example
^^^^^^^^

::

    AT+SYSRAM?
    +SYSRAM:148408,84044
    OK

Set Command
^^^^^^^^^^^

**Function:**

Query the memory usage under given capabilities.

**Command:**

::

    AT+SYSRAM=<caps>

**Response:**

::

    +SYSRAM:<caps_largest_free_block_size>,<caps_free_size>,<caps_minimum_free_size>,<caps_total_size>
    OK

Parameters
^^^^^^^^^^

- **<caps>**: Capability value. See `Different capability definitions <https://github.com/espressif/esp-idf/blob/release/v6.1/components/heap/include/esp_heap_caps.h#L29-L55>`_ for details. Multiple values can be combined, e.g., ``AT+SYSRAM=0x1800`` represents ``MALLOC_CAP_INTERNAL | MALLOC_CAP_DEFAULT``.
- **<caps_largest_free_block_size>**: The maximum size of a free block that can be allocated under the given caps. Unit: byte.
- **<caps_free_size>**: The total size of all free blocks under the given caps. Unit: byte.
- **<caps_minimum_free_size>**: The minimum total size of all free blocks under the given caps since power-on. Unit: byte.
- **<caps_total_size>**: The total memory size under the given caps. Unit: byte.

Note
^^^^

- During system operation, if there is insufficient memory, the :term:`AT log port` will output ``alloc failed, size:<requested_size>, caps:<requested_caps>``. You can send ``AT+SYSRAM=<requested_caps>`` to check the memory usage under the current caps. The ``<caps_largest_free_block_size>`` determines whether a memory block of size ``<requested_size>`` can be allocated.

.. _cmd-SYSMSG:

:ref:`AT+SYSMSG <Basic-AT>`: Query or Set System Prompt Information
---------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the current system prompt information state.

**Command:**

::

    AT+SYSMSG?

**Response:**

::

    +SYSMSG:<state>
    OK

Set Command
^^^^^^^^^^^

**Function:**

Configure system prompt information. If you need more fine-grained management of AT messages, please use the :ref:`AT+SYSMSGFILTER <cmd-SYSMSGFILTER>` command.

**Command:**

::

    AT+SYSMSG=<state>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<state>**:

   - bit 0: Prompt information when quitting Network :term:`Passthrough Mode`, Bluetooth LE SPP and Bluetooth SPP.

     - 0: Print no prompt information when quitting Network :term:`Passthrough Mode`, Bluetooth LE SPP and Bluetooth SPP.
     - 1: Print ``+QUITT`` when quitting Network :term:`Passthrough Mode`, Bluetooth LE SPP and Bluetooth SPP.

   - bit 1: Connection prompt information type.

     - 0: Use simple prompt information, such as ``XX,CONNECT``.
     - 1: Use detailed prompt information, such as ``+LINK_CONN:status_type,link_id,ip_type,terminal_type,remote_ip,remote_port,local_port``.

   - bit 2: Connection status prompt information for Network :term:`Passthrough Mode`, Bluetooth LE SPP and Bluetooth SPP.

     - 0: Print no prompt information.
     - 1: Print one of the following prompt information when Wi-Fi, socket, Bluetooth LE or Bluetooth status is changed:

      ::

           - "CONNECT\r\n" or the message prefixed with "+LINK_CONN:"
           - "CLOSED\r\n"
           - "WIFI CONNECTED\r\n"
           - "WIFI GOT IP\r\n"
           - "WIFI GOT IPv6 LL\r\n"
           - "WIFI GOT IPv6 GL\r\n"
           - "WIFI DISCONNECT\r\n"
           - "+ETH_CONNECTED\r\n"
           - "+ETH_DISCONNECTED\r\n"
           - the message prefixed with "+ETH_GOT_IP:"
           - the message prefixed with "+STA_CONNECTED:"
           - the message prefixed with "+STA_DISCONNECTED:"
           - the message prefixed with "+DIST_STA_IP:"
           - the message prefixed with "+BLECONN:"
           - the message prefixed with "+BLEDISCONN:"
           - "+BLE_TT_MODE\r\n"
           - in passthrough mode, when enabling notify or indicate, the message prefixed with "+WRITE:" will be printed

Notes
^^^^^

- The configuration changes will be saved in the NVS partition if ``AT+SYSSTORE=1``.
- If you set bit 0 to 1, it will prompt "+QUITT" when you quit :term:`Passthrough Mode`.
- If you set bit 1 to 1, it will impact the information of command :ref:`AT+CIPSTART <cmd-START>` and :ref:`AT+CIPSERVER <cmd-SERVER>`. It will supply "+LINK_CONN:status_type,link_id,ip_type,terminal_type,remote_ip,remote_port,local_port" instead of "XX,CONNECT".

Example
^^^^^^^^

::

    // print no prompt info when quitting passthrough mode
    // print detailed connection prompt info
    // print no prompt info when the connection status is changed
    AT+SYSMSG=2

or

::

    // In the transparent transmission mode, a prompt message will be printed when the Wi-Fi, socket, Bluetooth LE or Bluetooth status changes
    AT+SYSMSG=4

.. _cmd-SYSMSGFILTER:

:ref:`AT+SYSMSGFILTER <Basic-AT>`: Enable or Disable the :term:`system message` Filter
--------------------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the current :term:`system message` filtering state.

**Command:**

::

    AT+SYSMSGFILTER?

**Response:**

::

    +SYSMSGFILTER:<enable>

    OK

Set Command
^^^^^^^^^^^

**Function:**

Enable or disable the :term:`system message` filter.

**Command:**

::

    AT+SYSMSGFILTER=<enable>

**Response:**

::

    OK

Parameter
^^^^^^^^^

- **<enable>**:

    - 0: Disable system message filtering. System default value. When disabled, system messages will not be filtered by the set filter.
    - 1: Enable system message filtering. When it is enabled, the data matching the regular expression will be filtered out by AT, and MCU will not receive it, whereas the unmatched data will be sent to the MCU as it is.

Notes
^^^^^

- Please use :ref:`AT+SYSMSGFILTERCFG <cmd-SYSMSGFILTERCFG>` to set up system message filters. Then, use this command to enable the system message filtering to achieve more sophisticated system message management.
- Please use the :ref:`AT+SYSMSGFILTER=1 <cmd-SYSMSGFILTER>` command with caution. It is recommended that you disable the system message filtering promptly after enabling it to prevent the over-filtering of AT system messages.
- Before entering the :term:`Passthrough Mode`, it is strongly recommended to use the :ref:`AT+SYSMSGFILTER=0 <cmd-SYSMSGFILTER>` command to disable system message filtering.
- If you are working on secondary development of AT project, please use the following APIs to transmit data via the AT command port.

::

    // Data transmission via native AT command port. Data will not be filtered by AT+SYSMSGFILTER command, and AT will not actively wake up MCU before sending data (MCU wake-up function is set by AT+USERWKMCUCFG).
    int32_t esp_at_port_write_data_without_filter(uint8_t data, int32_t len);

    // Data transmission via AT command port with a filtering function. Data will be filtered by AT+SYSMSGFILTER command (if enabled), and AT will not actively wake up MCU before sending data (MCU wake-up function is set by AT+USERWKMCUCFG command).
    int32_t esp_at_port_write_data(uint8_t data, int32_t len);

    // Data transmission via AT command port with wake-up MCU function. Data will not be filtered by AT+SYSMSGFILTER command, and AT will actively wake up MCU before sending data (MCU wake-up function is set by AT+USERWKMCUCFG command).
    int32_t esp_at_port_active_write_data_without_filter(uint8_t data, int32_t len);

    // Data transmission via AT command port with wake-up MCU function and filtering function. Data will be filtered by AT+SYSMSGFILTER command (if enabled), and AT will actively wake up MCU before sending data (MCU wake-up function is set by AT+USERWKMCUCFG command).
    int32_t esp_at_port_active_write_data(uint8_t data, int32_t len);

Example
"""""""

For detailed examples, refer to :ref:`system message filtering example <example-sysmfgfilter>`.

.. _cmd-SYSMSGFILTERCFG:

:ref:`AT+SYSMSGFILTERCFG <Basic-AT>`: Query or Set the :term:`system message` Filters
--------------------------------------------------------------------------------------

* :ref:`sysmsgfiltercfg-query`
* :ref:`sysmsgfiltercfg-clear`
* :ref:`sysmsgfiltercfg-add`
* :ref:`sysmsgfiltercfg-delete`

.. _sysmsgfiltercfg-query:

Query the Filters
^^^^^^^^^^^^^^^^^

Query Command
"""""""""""""

**Command:**

::

    AT+SYSMSGFILTERCFG?

**Response:**

::

    +SYSMSGFILTERCFG:<index>,<"head_regexp">,<"tail_regexp">

    OK

Parameters
""""""""""

- **<index>**: The index of filters.
- **<"head_regexp">**: The regular expression of header.
- **<"tail_regexp">**: The regular expression of tail.

.. _sysmsgfiltercfg-clear:

Clear all the Filters
^^^^^^^^^^^^^^^^^^^^^

Set Command
"""""""""""

**Command:**

::

    AT+SYSMSGFILTERCFG=<operator>

**Response:**

::

    OK

Parameter
"""""""""

- **<operator>**:

    - 0: Clear all the filters. After clearing, you can free some heap size occupied by the filters.

Example
"""""""

::

    // Clear all the filters
    AT+SYSMSGFILTERCFG=0

.. _sysmsgfiltercfg-add:

Add a Filter
^^^^^^^^^^^^

Set Command
"""""""""""

**Command:**

::

    AT+SYSMSGFILTERCFG=<operator>,<head_regexp_len>,<tail_regexp_len>[,<cflags>]

**Response:**

::

    OK

    >

The :ref:`> Response <at-data-input>` indicates that AT is ready for receiving regular expressions from AT command port. You should enter the head regular expression and the tail regular expression. When the length reaches the ``<head_regexp_len>`` + ``<tail_regexp_len>`` value, the regular expression integrity check starts.

If the regular expression integrity check fails or the addition of filter fails, AT returns:

::

    ERROR

If the integrity of the regular expression is verified successfully and the filter is added successfully, AT returns:

::

    OK

Parameters
""""""""""

- **<operator>**:

    - 1: Add a filter. A filter contains a header regular expression and a tail regular expression.

- **<head_regexp_len>**: The length of the header regular expression. Range: [0,64]. If it is set to 0, the matching of the regular expression in the header is ignored, and ``<tail_regexp_len>`` cannot be 0.
- **<tail_regexp_len>**: The length of the tail regular expression. Range: [0,64]. If it is set to 0, the matching of the regular expression in the tail is ignored, and ``<head_regexp_len>`` cannot be 0.
- **<cflags>**: Optional parameter, the compilation flags for regular expressions. Please refer to `cflags description <https://linux.die.net/man/3/regcomp>`__. Default: 0.

  - bit 0: REG_EXTENDED, use POSIX Extended Regular Expression syntax.
  - bit 1: REG_ICASE, ignore case when matching.
  - bit 2: REG_NEWLINE, change the behavior of ``^`` and ``$`` to match the beginning and end of lines, rather than the beginning and end of the entire string.

Notes
""""""

- Please use this command to set up system message filters. Then, use :ref:`AT+SYSMSGFILTER <cmd-SYSMSGFILTER>` to enable the system message filtering to achieve more sophisticated system message management.
- For more details about header and tail regular expression format, refer to `POSIX Basic Regular Expression (BRE) <https://en.wikipedia.org/wiki/Regular_expression#POSIX_basic_and_extended>`_.
- In order to avoid :term:`system message` (TX data of AT command port) being filtered incorrectly, it is **strongly recommended** that the header regular expression starts with ``^`` and the tail regular expression ends with ``$``.
- Only when the system message matches both the header regular expression and the tail regular expression **at the same time** is the system message filtered. After filtering, the data matching the regular expression will be filtered out by AT, and MCU will not receive it, whereas the unmatched data will be sent to the MCU as it is. For example: if data is received with a length of n bytes, and the header regular expression matches data[0] ~ data[i], and the tail regular expression matches data[j] ~ data[n-1], then the data received by MCU will be data[i+1] ~ data[j-1].
- When the system message matches one filter, it will not continue to match other filters.
- When the system message matches the filter, the system message will not be cached, that is, the previous system message and the current system message will not be combined for matching.
- For devices with large throughput, it is **strongly recommended** that you limit the number of filters and disable system message filtering using the :ref:`AT+SYSMSGFILTER=0 <cmd-SYSMSGFILTER>` command in time.

Example
"""""""

::

    // Set the filter to filter out the "WIFI CONNECTED" system message report
    AT+SYSMSGFILTERCFG=1,17,0
    // After the command returns OK and >, enter "^WIFI CONNECTED\r\n" (Note: \r\n are 2 bytes, corresponding to 0D 0A in ASCII code)

    // Enable system message filtering
    AT+SYSMSGFILTER=1

    // Test filtering function
    AT+CWMODE=1
    AT+CWJAP="ssid","password"
    // AT no longer outputs "WIFI CONNECTED" system message report

For more examples of filtering system messages, refer to :ref:`system message filter example <example-sysmfgfilter>`.

.. _sysmsgfiltercfg-delete:

Delete a Filter
^^^^^^^^^^^^^^^

Set Command
"""""""""""

**Command:**

::

    AT+SYSMSGFILTERCFG=<operator>,<head_regexp_len>,<tail_regexp_len>[,<cflags>]

**Response:**

::

    OK

    >

The :ref:`> Response <at-data-input>` indicates that AT is ready for receiving regular expressions from AT command port. You should enter the head regular expression and the tail regular expression. When the length reaches the ``<head_regexp_len>`` + ``<tail_regexp_len>`` value, the regular expression integrity check starts.

If the regular expression integrity check fails or the deletion of filter fails, AT returns:

::

    ERROR

If the integrity of the regular expression is verified successfully and the filter is deleted successfully, AT returns:

::

    OK

Parameters
""""""""""

- **<operator>**:

    - 2: Delete a filter.

- **<head_regexp_len>**: The length of the header regular expression. Range: [0,64]. If it is set to 0, the ``<tail_regexp_len>`` cannot be 0.
- **<tail_regexp_len>**: The length of the tail regular expression. Range: [0,64]. If it is set to 0, the ``<head_regexp_len>`` cannot be 0.
- **<cflags>**: Optional parameter, the compilation flags for regular expressions. Please refer to `cflags description <https://linux.die.net/man/3/regcomp>`__. Default: 0.

  - bit 0: REG_EXTENDED, use POSIX Extended Regular Expression syntax.
  - bit 1: REG_ICASE, ignore case when matching.
  - bit 2: REG_NEWLINE, change the behavior of ``^`` and ``$`` to match the beginning and end of lines, rather than the beginning and end of the entire string.

Notes
""""""

- The filter to be deleted should be in the added filters.

Example
"""""""

::

    // Delete the filter added above
    AT+SYSMSGFILTERCFG=2,17,0
    // After the command returns OK and >, enter "^WIFI CONNECTED\r\n" (Note: \r\n are 2 bytes, corresponding to 0D 0A in ASCII code)

    // Test filtering function
    AT+CWMODE=1
    AT+CWJAP="ssid","password"
    // AT will output "WIFI CONNECTED" system message report again

.. _cmd-SYSFLASH:

:ref:`AT+SYSFLASH <Basic-AT>`: Query or Set User Partitions in Flash
-----------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query user partitions in flash.

**Command:**

::

    AT+SYSFLASH?

**Response:**

::

    +SYSFLASH:<partition>,<type>,<subtype>,<addr>,<size>
    OK

Set Command
^^^^^^^^^^^

**Function:**

Read, write, and erase the user partitions in flash.

**Command:**

::

    AT+SYSFLASH=<operation>,<partition>,<offset>,<length>

**Response:**

::

    +SYSFLASH:<length>,<data>
    OK

Parameters
^^^^^^^^^^

- **<operation>**:

   - 0: Erase sector.
   - 1: Write data into the user partition.
   - 2: Read data from the user partition.

- **<partition>**: name of user partition
- **<offset>**: offset of user partition
- **<length>**: data length
- **<type>**: type of user partition
- **<subtype>**: subtype of user partition
- **<addr>**: address of user partition
- **<size>**: size of user partition

Notes
^^^^^

- Please make sure that you have downloaded at_customize.bin before using this command. For more details, please refer to :doc:`../Compile_and_Develop/How_to_customize_partitions`.
- When erasing a partition, please erase the target partition in its entirety. This can be done by omitting the parameters ``<offset>`` and ``<length>``. For example, command ``AT+SYSFLASH=0,"mfg_nvs"`` can erase the entire "mfg_nvs" user partition.
- The introduction to partitions is in `ESP-IDF Partition Tables <https://docs.espressif.com/projects/esp-idf/en/latest/{IDF_TARGET_PATH_NAME}/api-guides/partition-tables.html>`_.
- If the operator is ``write``, AT first returns a new line and :ref:`> Response <at-data-input>` after the write command. You can then enter the data to write. The data length must equal ``<length>``, which must be greater than 0.
- After the write data has been received, wait for this command to return before sending the next command. A command sent immediately after the data may receive ``busy p...``.
- If the operator is ``write``, please make sure that you have already erased this partition.
- If you want to modify some data in the "mfg_nvs" partition, please use the :ref:`AT+SYSMFG <cmd-SYSMFG>` command (key-value pairs operation). If you want to modify total "mfg_nvs" partition, please use the :ref:`AT+SYSFLASH <cmd-SYSFLASH>` command (partition operation).
- When writing to a partition, the MCU should write data in multiple chunks to avoid memory exhaustion caused by writing too much data at once. For example, write 4 KB of data each time until the write is complete.

Example
^^^^^^^^

::

    // erase the "mfg_nvs" partition in its entirety.
    AT+SYSFLASH=0,"mfg_nvs",4096,8192

    // write a new "mfg_nvs" partition (size: 0x1C000) at offset 0 of the "mfg_nvs" partition.
    AT+SYSFLASH=1,"mfg_nvs",0,0x1C000

.. _cmd-SYSMFG:

:ref:`AT+SYSMFG <Basic-AT>`: Query or Set :term:`manufacturing nvs` User Partitions
------------------------------------------------------------------------------------

.. list::

    * :ref:`sysmfg-query`
    * :ref:`sysmfg-erase`
    * :ref:`sysmfg-read`
    * :ref:`sysmfg-write`
    * :ref:`sysmfg-md5`
    * :ref:`sysmfg-error`

.. _sysmfg-query:

Query Namespaces
^^^^^^^^^^^^^^^^^

**Function:**

Query all namespaces of :term:`manufacturing nvs` user partitions.

**Command:**

::

    AT+SYSMFG?

**Response:**

::

    +SYSMFG:<"namespace">

    OK

.. _sysmfg-erase:

Erase a namespace or key-value pair
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Set Command
"""""""""""

**Command:**

::

    AT+SYSMFG=<operation>,<"namespace">[,<"key">]

**Response:**

::

    OK

Parameters
"""""""""""

- **<operation>**:

   - 0: Erase operation
   - 1: Read operation
   - 2: Write operation
   - 3: Read MD5

- **<"namespace">**: namespace name.
- **<"key">**: key name. If this parameter is omitted, all key-value pairs of current ``<"namespace">`` will be erased. Otherwise, only the current key-value pair is erased.

Note
^^^^
- Please refer to the `Non-Volatile Storage (NVS) <https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/storage/nvs_flash.html>`_ documentation to understand the concept of namespace and key-value pairs.

Example
"""""""

::

    // Erase all key-value pairs of client_cert namespace (That is, erase all client certificates)
    AT+SYSMFG=0,"client_cert"

    // Erase the client_cert.0 key-value pair of client_cert namespace (That is, erase the first client certificate)
    AT+SYSMFG=0,"client_cert","client_cert.0"

.. _sysmfg-read:

Read a namespace or key-value pair
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Set Command
"""""""""""

**Command:**

::

    AT+SYSMFG=<operation>[,<"namespace">][,<"key">][,<offset>,<length>]

**Response:**

When ``<"namespace">`` and subsequent parameters are omitted, it returns:

::

    +SYSMFG:<"namespace">

    OK

When ``<"key">`` and subsequent parameters are omitted, it returns:

::

    +SYSMFG:<"namespace">,<"key">,<type>

    OK

In other cases, it returns:

::

    +SYSMFG:<"namespace">,<"key">,<type>,<length>,<value>

    OK

Parameters
""""""""""

- **<operation>**:

   - 0: Erase operation
   - 1: Read operation
   - 2: Write operation
   - 3: Read MD5

- **<"namespace">**: Namespace name.
- **<"key">**: key name.
- **<offset>**: The offset of the value.
- **<length>**: The length of the value.
- **<type>**: The type of the value.

  - 1: u8
  - 2: i8
  - 3: u16
  - 4: i16
  - 5: u32
  - 6: i32
  - 7: string
  - 8: binary

- **<value>**: The data of the value.

Note
^^^^
- Please refer to the `Non-Volatile Storage (NVS) <https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/storage/nvs_flash.html>`_ documentation to understand the concept of namespace and key-value pairs.

Example
"""""""

::

    // Read all namespaces
    AT+SYSMFG=1

    // Read all key-value pairs of client_cert namespace
    AT+SYSMFG=1,"client_cert"

    // Read the value of client_cert.0 key in client_cert namespace
    AT+SYSMFG=1,"client_cert","client_cert.0"

    // Read the value of client_cert.0 key in client_cert namespace, from offset: 100 place, read 200 bytes
    AT+SYSMFG=1,"client_cert","client_cert.0",100,200

.. _sysmfg-write:

Write a key-value pair to a namespace
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Set Command
"""""""""""

**Command:**

::

    AT+SYSMFG=<operation>,<"namespace">,<"key">,<type>,<value>

**Response:**

::

    OK

Parameters
""""""""""

- **<operation>**:

   - 0: erase operation
   - 1: read operation
   - 2: write operation
   - 3: read MD5

- **<"namespace">**: namespace name.
- **<"key">**: key name.
- **<type>**: The type of the value.

  - 1: u8
  - 2: i8
  - 3: u16
  - 4: i16
  - 5: u32
  - 6: i32
  - 7: string
  - 8: binary

- **<value>**: It means differently depending on the parameter ``<type>``:

  - If ``<type>`` is between 1-6, ``<value>`` represents the real value.
  - If ``<type>`` is between 7-8, ``<value>`` represents the length of the value. It must be greater than 0. After you send the command, AT will return :ref:`> Response <at-data-input>`, which indicates that AT is ready to receive data. You should enter the data of designated length. When the data length reaches the ``<value>`` value, the key-value pair will be written to the namespace immediately.

Note
^^^^
- Please refer to the `Non-Volatile Storage (NVS) <https://docs.espressif.com/projects/esp-idf/en/latest/esp32/api-reference/storage/nvs_flash.html>`_ documentation to understand the concept of namespace and key-value pairs.
- Before writing, you do not need to manually erase namespaces or key-value pairs (NVS will automatically erase key-value pairs as needed).
- If you want to modify some data in the "mfg_nvs" partition, please use the :ref:`AT+SYSMFG <cmd-SYSMFG>` command (key-value pairs operation). If you want to modify total "mfg_nvs" partition, please use the :ref:`AT+SYSFLASH <cmd-SYSFLASH>` command (partition operation).
- For more examples of using the AT+SYSMFG command, please refer to :doc:`../AT_Command_Examples/sysmfg_at_examples`.
- When modifying configurations, this command does not perform functional validation on the configuration values. Even if you configure incorrect values, they will be stored. Therefore, you need to ensure the correctness of the configuration data yourself.

Example
"""""""

::

    // Write a new value for client_cert.0 key into client_cert namespace (That is, update the 0th client certificate)
    AT+SYSMFG=2,"client_cert","client_cert.0",8,1164

    // Wait until AT command port returns ``>``, and then write 1164 bytes

.. _sysmfg-md5:

Read the MD5 of a Value
^^^^^^^^^^^^^^^^^^^^^^^

Set Command
"""""""""""

**Command:**

::

    AT+SYSMFG=<operation>,<"namespace">,<"key">

**Response:**

::

    +SYSMFG:<"namespace">,<"key">,<length>,<md5>

    OK

Parameters
""""""""""

- **<operation>**:

   - 0: Erase operation
   - 1: Read operation
   - 2: Write operation
   - 3: Read MD5

- **<"namespace">**: namespace name.
- **<"key">**: key name.
- **<length>**: number of bytes covered by the MD5. For a string value, the trailing ``\0`` is not included.
- **<md5>**: 32 lowercase hexadecimal characters. The digest covers the whole value. This operation does not take ``<offset>`` or a read length.

Note
^^^^

- Only string (``<type>`` 7) and binary (``<type>`` 8) are supported. Other types return ``ERROR``. With :ref:`AT+SYSLOG=1 <cmd-SYSLOG>`, ``+ERRNO`` is ``ESP_ERR_NVS_TYPE_MISMATCH``.
- Use this operation to check a stored string or binary value without reading it all back.

Example
"""""""

::

    AT+SYSMFG=3,"client_ca","client_ca.0"

.. _sysmfg-error:

Error Code
^^^^^^^^^^

The following description applies to all ``AT+SYSMFG`` operations. When an NVS or AT port operation fails, :ref:`AT+SYSLOG=1 <cmd-SYSLOG>` returns ``+ERRNO:<error_code>`` before ``ERROR``. See :ref:`+ERRNO <at-errno>`. A parameter error returns ``ERROR`` only.

.. _cmd-RFPOWER:

:ref:`AT+RFPOWER <Basic-AT>`: Query or Set RF TX Power
--------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the RF TX Power.

**Command:**

::

    AT+RFPOWER?

**Response:**

.. only:: esp32 or esp32c2 or esp32c3 or esp32c5 or esp32c6 or esp32c61

  When the current firmware includes Bluetooth LE:

  ::

    +RFPOWER:<wifi_power>,<ble_adv_power>,<ble_scan_power>,<ble_conn_power>
    OK

  When the current firmware does not include Bluetooth LE:

  ::

    +RFPOWER:<wifi_power>
    OK

.. only:: esp32s2

  ::

    +RFPOWER:<wifi_power>
    OK

Set Command
^^^^^^^^^^^

**Command:**

.. only:: esp32 or esp32c2 or esp32c3 or esp32c5 or esp32c6 or esp32c61

  ::

    AT+RFPOWER=[<wifi_power>][,<ble_adv_power>,<ble_scan_power>,<ble_conn_power>]

.. only:: esp32s2

  ::

    AT+RFPOWER=<wifi_power>

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<wifi_power>**: the unit is 0.25 dBm. For example, if you set the value to 78, the actual maximum RF Power value is 78 * 0.25 dBm = 19.5 dBm. After you configure it, please confirm the actual value by entering the command ``AT+RFPOWER?``. Default: 78.

  .. only:: esp32

    - For {IDF_TARGET_NAME} devices, the range is [40,84]:

      ========= ============ ============ ==========
      set value   get value  actual value actual dBm
      ========= ============ ============ ==========
      [40,43]   34           34           8.5
      [44,51]   44           44           11
      [52,55]   52           52           13
      [56,59]   56           56           14
      [60,65]   60           60           15
      [66,71]   66           66           16.5
      [72,77]   72           72           18
      [78,84]   78           78           19.5
      ========= ============ ============ ==========

  .. only:: esp32c3 or esp32c5 or esp32c6 or esp32c61 or esp32c2

    - For {IDF_TARGET_NAME} devices, the range is [40,84]:

      ========= ============ ============ ==========
      set value   get value  actual value actual dBm
      ========= ============ ============ ==========
      [40,80]   <set value>  <set value>  <set value> * 0.25
      [81,84]   <set value>  80           20
      ========= ============ ============ ==========

  .. only:: esp32s2

    - For {IDF_TARGET_NAME} devices, the range is [40,84]:

      ========= ============ ============ ==========
      set value   get value  actual value actual dBm
      ========= ============ ============ ==========
      [40,78]   <set value>  <set value>  <set value> * 0.25
      [79,84]   <set value>  78           19.5
      ========= ============ ============ ==========

.. only:: esp32

  - **<ble_adv_power>**: RF TX Power of Bluetooth LE advertising. Default: 0. Range: [0,7].

    - 0: 7 dBm
    - 1: 4 dBm
    - 2: 1 dBm
    - 3: -2 dBm
    - 4: -5 dBm
    - 5: -8 dBm
    - 6: -11 dBm
    - 7: -14 dBm

.. only:: esp32c3 or esp32c2 or esp32c5

  - **<ble_adv_power>**: RF TX Power of Bluetooth LE advertising. Default: 11. Range: [0,15].

    - 0: -24 dBm
    - 1: -21 dBm
    - 2: -18 dBm
    - 3: -15 dBm
    - 4: -12 dBm
    - 5: -9 dBm
    - 6: -6 dBm
    - 7: -3 dBm
    - 8: 0 dBm
    - 9: 3 dBm
    - 10: 6 dBm
    - 11: 9 dBm
    - 12: 12 dBm
    - 13: 15 dBm
    - 14: 18 dBm
    - 15: 20 dBm

.. only:: esp32c6 or esp32c61

  - **<ble_adv_power>**: RF TX Power of Bluetooth LE advertising. Default: 11. Range: [3,15].

    - 3: -15 dBm
    - 4: -12 dBm
    - 5: -9 dBm
    - 6: -6 dBm
    - 7: -3 dBm
    - 8: 0 dBm
    - 9: 3 dBm
    - 10: 6 dBm
    - 11: 9 dBm
    - 12: 12 dBm
    - 13: 15 dBm
    - 14: 18 dBm
    - 15: 20 dBm

.. only:: esp32

  - **<ble_scan_power>**: RF TX Power of Bluetooth LE scanning. The parameters are the same as ``<ble_adv_power>``. Default: 0.
  - **<ble_conn_power>**: RF TX Power of Bluetooth LE connecting. The same as ``<ble_adv_power>``. Default: 0.

.. only:: esp32c2 or esp32c3 or esp32c5 or esp32c6 or esp32c61

  - **<ble_scan_power>**: RF TX Power of Bluetooth LE scanning. The parameters are the same as ``<ble_adv_power>``. Default: 11.
  - **<ble_conn_power>**: RF TX Power of Bluetooth LE connecting. The same as ``<ble_adv_power>``. Default: 11.

Note
^^^^^

- Initialize Wi-Fi before setting the RF TX Power of Wi-Fi. When Wi-Fi is turned off, not initialized, or not included in the current firmware, the queried ``<wifi_power>`` is 0. The value is invalid, and the command cannot set the RF TX Power of Wi-Fi.

.. only:: esp32 or esp32c2 or esp32c3 or esp32c5 or esp32c6 or esp32c61

  - Initialize Bluetooth LE before setting the RF TX Power of Bluetooth LE. When Bluetooth LE is not initialized, the queried ``<ble_adv_power>``, ``<ble_scan_power>``, and ``<ble_conn_power>`` are 255. The values are invalid, and the command cannot set the RF TX Power of Bluetooth LE.
  - Set ``<ble_scan_power>`` and ``<ble_conn_power>`` to the same value as ``<ble_adv_power>``. Otherwise, these two parameters are automatically set to the value of ``<ble_adv_power>``.

.. only:: esp32c61

  - If you want to set the RF TX Power of Bluetooth LE, you need to configure it immediately after Bluetooth LE initialization. If Bluetooth LE scanning has been enabled even once, any subsequent command that sets the RF TX Power of Bluetooth LE will fail.

- The configuration changes are not saved in the flash. If you need to save them to flash, please refer to :ref:`Maximum TX Power Operations <sysmfg-max-tx-power>`.

.. _cmd-RFCAL:

:ref:`AT+RFCAL <Basic-AT>`: RF Full Calibration
-----------------------------------------------

Execute Command
^^^^^^^^^^^^^^^

**Command:**

::

    AT+RFCAL

**Response:**

::

    OK

Note
^^^^^

- {IDF_TARGET_NAME} will automatically perform RF full calibration on the first startup, and partial calibration on subsequent startups. For more details, please refer to `RF Calibration <https://docs.espressif.com/projects/esp-idf/en/latest/{IDF_TARGET_PATH_NAME}/api-guides/RF_calibration.html>`_.
- It is recommended to perform RF full calibration after firmware upgrade, changes to the device environment, or prolonged periods of device inactivity.

.. _cmd-SYSROLLBACK:

:ref:`AT+SYSROLLBACK <Basic-AT>`: Roll Back to the Previous Firmware
------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the address and version of the current running firmware and the rollback firmware.

**Command:**

::

    AT+SYSROLLBACK?

**Response:**

::

    +SYSROLLBACK:<running_app_addr>,<"running_app_version">,<rollback_app_addr>,<"rollback_app_version">
    OK

Execute Command
^^^^^^^^^^^^^^^

**Function:**

Roll back to the previous firmware.

**Command:**

::

    AT+SYSROLLBACK

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<running_app_addr>**: the address of the current running firmware.
- **<"running_app_version">**: the version of the current running firmware.
- **<rollback_app_addr>**: the address of the rollback firmware.
- **<"rollback_app_version">**: the version of the rollback firmware.

Note
^^^^^

.. list::

  - When performing a firmware rollback, {IDF_TARGET_NAME} first verifies the integrity of the target firmware. The rollback proceeds only if verification succeeds; otherwise, an error is returned.
  - It is recommended to roll back between patch versions. Rolling back across major versions is not recommended, as it may cause compatibility issues or even prevent the firmware from running. If you must roll back across major versions, please test and verify the functionality on your own product.
  :esp32c2: - For {IDF_TARGET_NAME}-2MB AT firmware, the compressed OTA partition stores a firmware image that, after decompression, is identical to the currently running firmware. Therefore, a true firmware switch cannot be performed.
  :esp32c5 or esp32c61: - For {IDF_TARGET_NAME}-4MB AT firmware, the compressed OTA partition stores a firmware image that, after decompression, is identical to the currently running firmware. Therefore, a true firmware switch cannot be performed.
  :esp32c2 or esp32c3 or esp32c6 or esp32 or esp32s2: - The rollback function operates independently of the OTA upgrade process and can directly switch execution to the firmware version stored in the other OTA partition.

.. _cmd-SETTIME:

:ref:`AT+SYSTIMESTAMP <Basic-AT>`: Query or Set Local Time Stamp
------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the time stamp.

**Command:**

::

    AT+SYSTIMESTAMP?

**Response:**

::

    +SYSTIMESTAMP:<Unix_timestamp>
    OK

Set Command
^^^^^^^^^^^

**Function:**

Set local time stamp. It will be the same as SNTP time when the SNTP time is updated.

**Command:**

::

    AT+SYSTIMESTAMP=<Unix_timestamp>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<Unix-timestamp>**: Unix timestamp. Unit: second.

Example
^^^^^^^^

::

    AT+SYSTIMESTAMP=1565853509    //2019-08-15 15:18:29

.. _cmd-SYSLOG:

:ref:`AT+SYSLOG <Basic-AT>`: Enable or Disable the AT Error Code Prompt
----------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query whether the AT error code prompt is enabled or not.

**Command:**

::

    AT+SYSLOG?

**Response:**

::

    +SYSLOG:<status>

    OK

Set Command
^^^^^^^^^^^

**Function:**

Enable or disable the AT error code prompt.

**Command:**

::

    AT+SYSLOG=<status>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<status>**: enable or disable

   - 0: disable
   - 1: enable

Example
^^^^^^^^

::

   // enable AT error code prompt
   AT+SYSLOG=1

   OK
   AT+FAKE
   ERR CODE:0x01090000

   ERROR


::

   // disable AT error code prompt
   AT+SYSLOG=0

   OK
   AT+FAKE
   // No `ERR CODE:0x01090000`

   ERROR

The error code is a 32-bit hexadecimal value and defined as follows:

.. list-table::
   :header-rows: 1

   * - category
     - subcategory
     - extension
   * - bit 32 – bit 24
     - bit 23 – bit 16
     - bit 15 – bit 0

- **category:** stationary value 0x01.
- **subcategory:** error type.

   .. list-table:: Subcategory of Error Code
      :header-rows: 1

      * - Error Type
        - Error Code
        - Description
      * - ESP_AT_SUB_OK
        - 0x00
        - OK
      * - ESP_AT_SUB_COMMON_ERROR
        - 0x01
        - reserved
      * - ESP_AT_SUB_NO_TERMINATOR
        - 0x02
        - terminator character not found ("\r\n" expected)
      * - ESP_AT_SUB_NO_AT
        - 0x03
        - Starting AT not found (or at, At or aT entered)
      * - ESP_AT_SUB_PARA_LENGTH_MISMATCH
        - 0x04
        - parameter length mismatch
      * - ESP_AT_SUB_PARA_TYPE_MISMATCH
        - 0x05
        - parameter type mismatch
      * - ESP_AT_SUB_PARA_NUM_MISMATCH
        - 0x06
        - parameter number mismatch
      * - ESP_AT_SUB_PARA_INVALID
        - 0x07
        - the parameter is invalid
      * - ESP_AT_SUB_PARA_PARSE_FAIL
        - 0x08
        - parse parameter fail
      * - ESP_AT_SUB_UNSUPPORT_CMD
        - 0x09
        - the command is not supported
      * - ESP_AT_SUB_CMD_EXEC_FAIL
        - 0x0A
        - the command execution failed
      * - ESP_AT_SUB_CMD_PROCESSING
        - 0x0B
        - processing of previous command is in progress
      * - ESP_AT_SUB_CMD_OP_ERROR
        - 0x0C
        - the command operation type is error

- **extension:** error extension information. There are different extensions for different subcategory. For more information, please see the ``components/at/include/esp_at.h``.

For example, the error code ``ERR CODE:0x01090000`` means the command is not supported.

.. _cmd-WKCFG:

:ref:`AT+SLEEPWKCFG <Basic-AT>`: Set the Light-sleep Wakeup Source and Awake GPIO
-----------------------------------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+SLEEPWKCFG=<wakeup source>,<param1>[,<param2>]

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<wakeup source>**:

   - 0: Reserved, not supported now.
   - 1: Reserved, not supported now.
   - 2: Wakeup by GPIO.

- **<param1>**:

   - If the wakeup source is GPIO, it means the GPIO number.
   - Reserved, not supported now.

- **<param2>**:

   - If the wakeup source is GPIO, it means the wakeup level:

     - 0: Low level.
     - 1: High level.

Example
^^^^^^^^

::

    // GPIO12 wakeup, low level
    AT+SLEEPWKCFG=2,12,0

Note
^^^^

- The wake-up pin must be driven to a valid logic level and should not be left floating. It must be either high or low.

.. _cmd-SYSSTORE:

:ref:`AT+SYSSTORE <Basic-AT>`: Query or Set Parameter Store Mode
------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the AT parameter store mode.

**Command:**

::

    AT+SYSSTORE?

**Response:**

::

    +SYSSTORE:<store_mode>

    OK

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+SYSSTORE=<store_mode>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<store_mode>**:

   - 0: Command configuration is not stored into flash.
   - 1: Command configuration is stored into flash. (Default)

Note
^^^^^

- This command affects set commands only. Query commands are always fetched from RAM.
- Affected commands:

.. list::

  - :ref:`AT+SYSMSG <cmd-SYSMSG>`
  - :ref:`AT+CWMODE <cmd-MODE>`
  :esp32c5: - :ref:`AT+CWBANDMODE <cmd-CWBANDMODE>`
  - :ref:`AT+CWBANDWIDTH <cmd-CWBANDWIDTH>`
  - :ref:`AT+CIPV6 <cmd-IPV6>`
  - :ref:`AT+CWCONFIG <cmd-CWCONFIG>`
  - :ref:`AT+CWJAP <cmd-JAP>`
  - :ref:`AT+CWSAP <cmd-SAP>`
  - :ref:`AT+CWRECONNCFG <cmd-RECONNCFG>`
  - :ref:`AT+CIPAP <cmd-IPAP>`
  - :ref:`AT+CIPSTA <cmd-IPSTA>`
  - :ref:`AT+CIPAPMAC <cmd-APMAC>`
  - :ref:`AT+CIPSTAMAC <cmd-STAMAC>`
  - :ref:`AT+CIPDNS <cmd-DNS>`
  - :ref:`AT+CIPSSLCCONF <cmd-SSLCCONF>`
  - :ref:`AT+CIPRECONNINTV <cmd-AUTOCONNINT>`
  - :ref:`AT+CIPTCPOPT <cmd-TCPOPT>`
  - :ref:`AT+CWDHCPS <cmd-DHCPS>`
  - :ref:`AT+CWDHCP <cmd-DHCP>`
  - :ref:`AT+CWSTAPROTO <cmd-STAPROTO>`
  - :ref:`AT+CWAPPROTO <cmd-APPROTO>`
  - :ref:`AT+CWJEAP <cmd-JEAP>`
  :esp32: - :ref:`AT+CIPETH <cmd-ETHIP>`
  :esp32: - :ref:`AT+CIPETHMAC <cmd-ETHMAC>`
  :esp32 or esp32c3: - :ref:`AT+BLENAME <cmd-BNAME>`
  :esp32: - :ref:`AT+BTNAME <cmd-BTNAME>`
  :esp32 or esp32c3: - :ref:`AT+BLEADVPARAM <cmd-BADVP>`
  :esp32 or esp32c3: - :ref:`AT+BLEADVDATA <cmd-BADVD>`
  :esp32 or esp32c3: - :ref:`AT+BLEADVDATAEX <cmd-BADVDEX>`
  :esp32 or esp32c3: - :ref:`AT+BLESCANRSPDATA <cmd-BSCANR>`
  :esp32 or esp32c3: - :ref:`AT+BLESCANPARAM <cmd-BSCANP>`
  :esp32: - :ref:`AT+BTSCANMODE <cmd-BTSCANMODE>`
  :not esp32s2: - :ref:`AT+BLEOTANAME <cmd-BLEOTANAME>`

Examples
^^^^^^^^

::

   AT+SYSSTORE=0
   AT+CWMODE=1  // Not stored into flash
   AT+CWJAP="test","1234567890" // Not stored into flash

   AT+SYSSTORE=1
   AT+CWMODE=3  // Stored into flash
   AT+CWJAP="test","1234567890" // Stored into flash

.. _cmd-SYSREG:

:ref:`AT+SYSREG <Basic-AT>`: Read or Write the Register
--------------------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+SYSREG=<direct>,<address>[,<write value>]

**Response:**

::

    +SYSREG:<read value>    // Only in read mode
    OK

Parameters
^^^^^^^^^^

- **<direct>**: read or write register.

   - 0: Read register.
   - 1: Write register.

- **<address>**: (uint32) register address. You can refer to Technical Reference Manuals.
- **<write value>**: (uint32) write value (only in write mode).

Note
^^^^^

- AT does not check address. Make sure that the registers you are operating on are valid.

.. only:: esp32c3

  .. _cmd-SYSTEMP:

  :ref:`AT+SYSTEMP <Basic-AT>`: Read the Internal Chip Celsius Temperature Value
  ------------------------------------------------------------------------------

  **Function:**

  Read data from the internal chip temperature sensor and convert it into values in Celsius degrees.

  Query Command
  ^^^^^^^^^^^^^

  **Command:**

  ::

      AT+SYSTEMP?

  **Response:**

  ::

      +SYSTEMP:<value>
      OK

  Parameter
  ^^^^^^^^^

  - **<value>**: Celsius temperature value. Floating point type with two decimal places.
