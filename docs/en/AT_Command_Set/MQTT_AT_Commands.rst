.. _MQTT-AT:

MQTT AT Commands
================

:link_to_translation:`zh_CN:[中文]`

- :ref:`Introduction <cmd-mqtt-intro>`
- :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`: Set MQTT user configuration.
- :ref:`AT+MQTTLONGCLIENTID <cmd-MQTTLONGCLIENTID>`: Set MQTT client ID.
- :ref:`AT+MQTTLONGUSERNAME <cmd-MQTTLONGUSERNAME>`: Set MQTT username.
- :ref:`AT+MQTTLONGPASSWORD <cmd-MQTTLONGPASSWORD>`: Set MQTT password.
- :ref:`AT+MQTTCONNCFG <cmd-MQTTCONNCFG>`: Set configuration of MQTT connection.
- :ref:`AT+MQTTALPN <cmd-MQTTALPN>`: Set MQTT Application Layer Protocol Negotiation (ALPN).
- :ref:`AT+MQTTSNI <cmd-MQTTSNI>`: Set MQTT Server Name Indication (SNI).
- :ref:`AT+MQTTCONN <cmd-MQTTCONN>`: Connect to MQTT Brokers.
- :ref:`AT+MQTTPUB <cmd-MQTTPUB>`: Publish MQTT Messages in string.
- :ref:`AT+MQTTPUBRAW <cmd-MQTTPUBRAW>`: Publish long MQTT messages.
- :ref:`AT+MQTTSUB <cmd-MQTTSUB>`: Subscribe to MQTT topics.
- :ref:`AT+MQTTUNSUB <cmd-MQTTUNSUB>`: Unsubscribe from MQTT topics.
- :ref:`AT+MQTTCLEAN <cmd-MQTTCLEAN>`: Close MQTT connections.
- :ref:`MQTT AT Error Codes <MQTTErrCod>`
- :ref:`MQTT AT Notes <MQTTNote>`

.. _cmd-mqtt-intro:

Introduction
------------

.. important::
  - Currently, AT firmware for {IDF_TARGET_NAME} series supports `MQTT Version 3.1.1 <https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html>`_.
  - The default AT firmware supports all the AT commands mentioned on this page. If you don't need {IDF_TARGET_NAME} to support MQTT commands, you can compile the ESP-AT project by following the steps in :doc:`Compile ESP-AT Project Locally <../Compile_and_Develop/How_to_clone_project_and_compile_it>` documentation. In step 5 of the project configuration, make the following selections:

    - Disable ``Component config`` > ``AT`` > ``AT MQTT command support``

  - For MQTT connection to local Broker examples, see :doc:`MQTT AT Examples <../AT_Command_Examples/MQTT_AT_Examples>`.
  - For MQTT connection to AWS IoT examples, see :doc:`MQTT Cloud Connection AT Examples <../AT_Command_Examples/mqtt-at-examples-for-cloud>`.

.. _cmd-MQTTUSERCFG:

:ref:`AT+MQTTUSERCFG <MQTT-AT>`: Set MQTT User Configuration
-------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Set MQTT User Configuration.

**Command:**

::

    AT+MQTTUSERCFG=<LinkID>,<scheme>,<"client_id">,<"username">,<"password">,<cert_key_ID>,<CA_ID>,<"path">

**Response:**

::

   OK

Parameters
^^^^^^^^^^

- **<LinkID>**: currently only supports link ID 0.
- **<scheme>**:

   - 1: MQTT over TCP.
   - 2: MQTT over TLS (no certificate verify).
   - 3: MQTT over TLS (verify server certificate).
   - 4: MQTT over TLS (provide client certificate).
   - 5: MQTT over TLS (verify server certificate and provide client certificate).
   - 6: MQTT over WebSocket (based on TCP).
   - 7: MQTT over WebSocket Secure (based on TLS, no certificate verify).
   - 8: MQTT over WebSocket Secure (based on TLS, verify server certificate).
   - 9: MQTT over WebSocket Secure (based on TLS, provide client certificate).
   - 10: MQTT over WebSocket Secure (based on TLS, verify server certificate and provide client certificate).

- **<"client_id">**: MQTT client ID. Maximum length: 256 bytes.
- **<"username">**: the username to login to the MQTT broker. Maximum length: 64 bytes.
- **<"password">**: the password to login to the MQTT broker. Maximum length: 64 bytes.
- **<cert_key_ID>**: certificate ID. Currently, ESP-AT only supports one certificate for ID 0.
- **<CA_ID>**: CA ID. Currently, ESP-AT only supports one CA for ID 0.
- **<"path">**: the path of the resource. Maximum length: 32 bytes.

Note
^^^^^

- The length of the entire AT command should be less than 256 bytes.
- If you want to use your own certificate at runtime, use the :ref:`AT+SYSMFG <cmd-SYSMFG>` command to update the MQTT certificate (for detailed steps, please refer to :ref:`AT+SYSMFG command examples <sysmfg-pki>`, the certificate configuration method is the same as SSL certificates). If you want to pre-burn your own certificate, please refer to :doc:`../Compile_and_Develop/How_to_update_pki_config`.
- If ``<scheme>`` is configured to 3, 5, 8, or 10, in order to check the server certificate validity period, please make sure {IDF_TARGET_NAME} has obtained the current time before sending the :ref:`AT+MQTTCONN <cmd-MQTTCONN>` command. (You can send :ref:`AT+CIPSNTPCFG <cmd-SNTPCFG>` command to configure SNTP and obtain the current time, and send :ref:`AT+CIPSNPTIME? <cmd-SNTPT>` command to query the current time.)
- For TLS protocol version configuration, please refer to the :ref:`modify tls protocol version note <modify-tls-version>`.

.. _cmd-MQTTLONGCLIENTID:

:ref:`AT+MQTTLONGCLIENTID <MQTT-AT>`: Set MQTT Client ID
--------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Set MQTT Client ID.

**Command:**

::

    AT+MQTTLONGCLIENTID=<LinkID>,<length>

**Response:**

::

    OK

    >

This :ref:`> Response <at-data-input>` indicates that AT is ready for receiving MQTT Client ID. You should enter the Client ID, and when the Client ID length reaches the ``<length>`` value, the system returns:

::

    OK

Parameters
^^^^^^^^^^

- **<LinkID>**: currently only supports link ID 0.
- **<length>**: MQTT client ID length. Range: [1,1024].

Notes
^^^^^

- The command :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` can also set MQTT client ID. The differences between the two commands include:

   - You can use :ref:`AT+MQTTLONGCLIENTID <cmd-MQTTLONGCLIENTID>` to set a relatively long client ID since there is a limitation on the length of the :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` command.
   - You should set :ref:`AT+MQTTLONGCLIENTID <cmd-MQTTLONGCLIENTID>` after setting the :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` command.

.. _cmd-MQTTLONGUSERNAME:

:ref:`AT+MQTTLONGUSERNAME <MQTT-AT>`: Set MQTT Username
-------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Set MQTT username.

**Command:**

::

    AT+MQTTLONGUSERNAME=<LinkID>,<length>

**Response:**

::

    OK

    >

This :ref:`> Response <at-data-input>` indicates that AT is ready for receiving MQTT username. You should enter the MQTT username, and when the MQTT username length reaches the ``<length>`` value, the system returns:

::

    OK

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<length>**: MQTT username length. Range: [1,1024].

Notes
^^^^^

- The command :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` can also set MQTT username. The differences between the two commands include:

   - You can use :ref:`AT+MQTTLONGUSERNAME <cmd-MQTTLONGUSERNAME>` to set a relatively long username since there is a limitation on the length of the :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` command.
   - You should set :ref:`AT+MQTTLONGUSERNAME <cmd-MQTTLONGUSERNAME>` after setting the command :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`.

.. _cmd-MQTTLONGPASSWORD:

:ref:`AT+MQTTLONGPASSWORD <MQTT-AT>`: Set MQTT Password
-------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Set MQTT password.

**Command:**

::

    AT+MQTTLONGPASSWORD=<LinkID>,<length>

**Response:**

::

    OK

    >

This :ref:`> Response <at-data-input>` indicates that AT is ready for receiving MQTT password. You should enter the MQTT password, and when the MQTT password length reaches the ``<length>`` value, the system returns:

::

    OK

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<length>**: MQTT password length. Range: [1,1024].

Notes
^^^^^

- The command :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` can also set MQTT password. The differences between the two commands include:

   - You can use :ref:`AT+MQTTLONGPASSWORD <cmd-MQTTLONGPASSWORD>` to set a relatively long password since there is a limitation on the length of the :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` command.
   - You should set :ref:`AT+MQTTLONGPASSWORD <cmd-MQTTLONGPASSWORD>` after setting the command :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`.

.. _cmd-MQTTCONNCFG:

:ref:`AT+MQTTCONNCFG <MQTT-AT>`: Set Configuration of MQTT Connection
-------------------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Set configuration of MQTT Connection.

**Command:**

::

    AT+MQTTCONNCFG=<LinkID>,<keepalive>,<disable_clean_session>,<"lwt_topic">,<"lwt_msg">,<lwt_qos>,<lwt_retain>

**Response:**

::

   OK

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<keepalive>**: timeout of MQTT ping. Unit: second. Range [0,7200]. The default value is 0, which will be force-changed to 120 s.
- **<disable_clean_session>**: set MQTT clean session. For more details about this parameter, please refer to the section `Clean Session <http://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.pdf>`_ in *MQTT Version 3.1.1*.

   - 0: Enable clean session.
   - 1: Disable clean session.

- **<"lwt_topic">**: LWT (Last Will and Testament) message topic. Maximum length: 128 bytes.
- **<"lwt_msg">**: LWT message. Maximum length: 128 bytes.
- **<lwt_qos>**: LWT QoS, which can be set to 0, 1, or 2. Default: 0.
- **<lwt_retain>**: LWT retain, which can be set to 0 or 1. Default: 0.

Note
^^^^

- Before setting this command, you should set :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`.

.. _cmd-MQTTALPN:

:ref:`AT+MQTTALPN <MQTT-AT>`: Set MQTT Application Layer Protocol Negotiation (ALPN)
-------------------------------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Set MQTT Application Layer Protocol Negotiation (ALPN).

**Command:**

::

    AT+MQTTALPN=<LinkID>,<alpn_counts>[,<"alpn">][,<"alpn">][,<"alpn">]

**Response:**

::

   OK

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<alpn_counts>**: the number of <"alpn"> parameters. Range: [0,5].

  - 0: Clean the MQTT ALPN configuration.
  - [1,5]: Set the MQTT ALPN configuration.

- **<"alpn">**: you can send more than one ALPN in ClientHello to the server.

Notes
^^^^^

- The length of the entire AT command should be less than 256 bytes.
- MQTT ALPN will be effective only if the MQTT connection is based on TLS or WSS.
- You should set :ref:`AT+MQTTALPN <cmd-MQTTALPN>` after setting the command :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`.

Example
^^^^^^^^

::

    AT+CWMODE=1
    AT+CWJAP="ssid","password"
    AT+CIPSNTPCFG=1,8,"ntp1.aliyun.com","ntp2.aliyun.com"
    AT+MQTTUSERCFG=0,5,"{IDF_TARGET_NAME}","espressif","1234567890",0,0,""
    AT+MQTTALPN=0,2,"mqtt-ca.cn","mqtt-ca.us"
    AT+MQTTCONN=0,"192.168.200.2",8883,1

.. _cmd-MQTTSNI:

:ref:`AT+MQTTSNI <MQTT-AT>`: Set MQTT Server Name Indication (SNI)
-------------------------------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Set MQTT Server Name Indication (SNI).

**Command:**

::

    AT+MQTTSNI=<LinkID>,<"sni">

**Response:**

::

   OK

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<"sni">**: MQTT Server Name Indication. You can send it in ClientHello to the server.

Notes
^^^^^

- The length of the entire AT command should be less than 256 bytes.
- MQTT SNI will be effective only if the MQTT connection is based on TLS or WSS.
- You should set :ref:`AT+MQTTSNI <cmd-MQTTSNI>` after setting the command :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`.

Example
^^^^^^^^

::

    AT+CWMODE=1
    AT+CWJAP="ssid","password"
    AT+CIPSNTPCFG=1,8,"ntp1.aliyun.com","ntp2.aliyun.com"
    AT+MQTTUSERCFG=0,5,"{IDF_TARGET_NAME}","espressif","1234567890",0,0,""
    AT+MQTTSNI=0,"my_specific_prefix.iot.my_aws_region.amazonaws.com"
    AT+MQTTCONN=0,"my_specific_prefix.iot.my_aws_region.amazonaws.com",8883,1

.. _cmd-MQTTCONN:

:ref:`AT+MQTTCONN <MQTT-AT>`: Connect to MQTT Brokers
--------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the MQTT broker that {IDF_TARGET_NAME} are connected to.

**Command:**

::

    AT+MQTTCONN?

**Response:**

::

    +MQTTCONN:<LinkID>,<state>,<scheme>,<"host">,<port>,<"path">,<reconnect>
    OK

Set Command
^^^^^^^^^^^

**Function:**

Connect to an MQTT broker.

**Command:**

::

    AT+MQTTCONN=<LinkID>,<"host">,<port>,<reconnect>[,<timeout_ms>]

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<"host">**: MQTT broker domain. Maximum length: 128 bytes.
- **<port>**: MQTT broker port. Maximum: port 65535.
- **<"path">**: path. Maximum length: 32 bytes.
- **<reconnect>**:

   - 0: MQTT will not reconnect automatically. If MQTT connection established and then disconnected, you cannot use this command to reestablish MQTT connection. Please send :ref:`AT+MQTTCLEAN=0 <cmd-MQTTCLEAN>` command to clean MQTT connection first, reconfigure the connection parameters, and then establish a new MQTT connection.
   - 1: MQTT will reconnect automatically. It takes more resources.

- **<timeout_ms>**: timeout for the command. Unit: milliseconds. Range: [3000,60000]. Default: 15000 milliseconds.
- **<state>**: MQTT state.

   - 0: MQTT uninitialized.
   - 1: Already set :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`.
   - 2: Already set :ref:`AT+MQTTCONNCFG <cmd-MQTTCONNCFG>`.
   - 3: Connection disconnected.
   - 4: Connection established.
   - 5: Connected, but did not subscribe to any topic.
   - 6: Connected, and subscribed to MQTT topics.

- **<scheme>**:

   - 1: MQTT over TCP.
   - 2: MQTT over TLS (no certificate verify).
   - 3: MQTT over TLS (verify server certificate).
   - 4: MQTT over TLS (provide client certificate).
   - 5: MQTT over TLS (verify server certificate and provide client certificate).
   - 6: MQTT over WebSocket (based on TCP).
   - 7: MQTT over WebSocket Secure (based on TLS, verify no certificate).
   - 8: MQTT over WebSocket Secure (based on TLS, verify server certificate).
   - 9: MQTT over WebSocket Secure (based on TLS, provide client certificate).
   - 10: MQTT over WebSocket Secure (based on TLS, verify server certificate and provide client certificate).

Notes
^^^^^

- After ``ERROR``, AT does not report ``+MQTTCONNECTED`` for that attempt.

.. _cmd-MQTTPUB:

:ref:`AT+MQTTPUB <MQTT-AT>`: Publish MQTT Messages in String
---------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Publish MQTT messages in string to a defined topic. If the amount of data you publish is relatively large, and the length of a single AT command has exceeded the threshold of ``256``, please use the :ref:`AT+MQTTPUBRAW <cmd-MQTTPUBRAW>` command.

**Command:**

::

    AT+MQTTPUB=<LinkID>,<"topic">,<"data">,<qos>,<retain>[,<timeout_ms>]

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<"topic">**: MQTT topic. Maximum length: 128 bytes.
- **<data>**: MQTT message in string.
- **<qos>**: QoS of message, which can be set to 0, 1, or 2. Default: 0.
- **<retain>**: retain flag.
- **<timeout_ms>**: timeout for the command. Unit: milliseconds. Range: [3000,60000]. Default: 15000 milliseconds.

Notes
^^^^^

- The length of the entire AT command should be less than 256 bytes.
- This command cannot send data ``\0``. If you need to send ``\0``, please use the command :ref:`AT+MQTTPUBRAW <cmd-MQTTPUBRAW>` instead.
- ``OK`` is returned after the publish completes.

Example
^^^^^^^^

::

    AT+CWMODE=1
    AT+CWJAP="ssid","password"
    AT+MQTTUSERCFG=0,1,"{IDF_TARGET_NAME}","espressif","1234567890",0,0,""
    AT+MQTTCONN=0,"192.168.10.234",1883,0
    AT+MQTTPUB=0,"topic","\"{\"timestamp\":\"20201121085253\"}\"",0,0  // When sending this command, please pay attention to whether special characters need to be escaped.

.. _cmd-MQTTPUBRAW:

:ref:`AT+MQTTPUBRAW <MQTT-AT>`: Publish Long MQTT Messages
----------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Publish long MQTT messages to a defined topic. If the amount of data you publish is relatively small, and the length of a single AT command is not greater than the threshold of ``256``, you also can use the :ref:`AT+MQTTPUB <cmd-MQTTPUB>` command.

**Command:**

::

    AT+MQTTPUBRAW=<LinkID>,<"topic">,<length>,<qos>,<retain>[,<timeout_ms>]

**Response:**

::

    OK
    >

The :ref:`> Response <at-data-input>` indicates that AT is ready for receiving serial data, and you can enter the data now. When the requirement of message length determined by the parameter ``<length>`` is met, the transmission starts.

If the transmission is successful, AT returns:

::

    +MQTTPUB:OK

Otherwise, it returns:

::

    +MQTTPUB:FAIL

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<"topic">**: MQTT topic. Maximum length: 128 bytes.
- **<length>**: length of MQTT message. The maximum length is limited by available memory.
- **<qos>**: QoS of the published message, which can be set to 0, 1, or 2. Default is 0.
- **<retain>**: retain flag.
- **<timeout_ms>**: timeout for the command. Unit: milliseconds. Range: [3000,60000]. Default: 15000 milliseconds.

Notes
^^^^^

- ``<length>`` must be greater than 0.
- ``+MQTTPUB:OK`` is returned after the publish completes.

.. _cmd-MQTTSUB:

:ref:`AT+MQTTSUB <MQTT-AT>`: Subscribe to MQTT Topics
--------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

List all MQTT topics that have been already subscribed.

**Command:**

::

    AT+MQTTSUB?


**Response:**

::

    +MQTTSUB:<LinkID>,<state>,<"topic1">,<qos>
    +MQTTSUB:<LinkID>,<state>,<"topic2">,<qos>
    +MQTTSUB:<LinkID>,<state>,<"topic3">,<qos>
    ...
    OK

Set Command
^^^^^^^^^^^

**Function:**

Subscribe to defined MQTT topics with defined QoS. Multiple topics are available for subscription (up to 10 topics are recorded locally for querying and automatic resubscription).

**Command:**

::

    AT+MQTTSUB=<LinkID>,<"topic">,<qos>[,<timeout_ms>]


**Response:**

::

    OK

When AT receives MQTT messages of the subscribed topic, it will prompt:

::

    +MQTTSUBRECV:<LinkID>,<"topic">,<data_length>,data

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<state>**: MQTT state.

   - 0: MQTT uninitialized.
   - 1: Already set :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`.
   - 2: Already set :ref:`AT+MQTTCONNCFG <cmd-MQTTCONNCFG>`.
   - 3: Connection disconnected.
   - 4: Connection established.
   - 5: Connected, but subscribe to no topic.
   - 6: Connected, and subscribed to MQTT topics.

- **<"topic">**: the topic that is subscribed to.
- **<qos>**: the QoS that is subscribed to.
- **<timeout_ms>**: timeout for the command. Unit: milliseconds. Range: [3000,60000]. Default: 15000 milliseconds.

Note
^^^^

- ``OK`` is returned after the subscription completes.
- ESP-AT stores up to 10 subscribed topics in its local table for ``AT+MQTTSUB?`` queries and automatic resubscription after a reconnection. Subscribing to more than 10 topics still sends the request to the broker and delivers ``+MQTTSUBRECV`` messages on the current connection, but topics beyond the first 10 will not appear in ``AT+MQTTSUB?`` and will not be automatically resubscribed after a reconnection.
- In ``+MQTTSUBRECV:<LinkID>,<"topic">,<data_length>,data``, ``data`` consists of exactly ``<data_length>`` raw bytes (which may contain ``\0``, ``\r``, or ``\n``) followed by ``\r\n``. Parse the header up to the comma after ``<data_length>``, then read ``<data_length>`` bytes directly instead of splitting by ``\r\n``.
- Due to MTU limitations or traffic policy management on each WAN routing node, a single message sent by the MQTT broker may eventually be split into multiple messages received by the {IDF_TARGET_NAME} device. Therefore, {IDF_TARGET_NAME} may receive multiple ``+MQTTSUBRECV`` messages.
- If the {IDF_TARGET_NAME} device receives an MQTT message whose length exceeds 1024 bytes (including the MQTT header and MQTT payload), it will also be split into multiple ``+MQTTSUBRECV`` messages. In this case, you can increase the MQTT buffer size as follows to avoid this situation.

  - ``./build.py menuconfig`` > ``Component config`` > ``ESP-MQTT Configurations`` > ``MQTT Using custom configurations``
  - ``./build.py menuconfig`` > ``Component config`` > ``ESP-MQTT Configurations`` > ``MQTT Using custom configurations`` > ``Default MQTT Buffer Size`` > ``1460``

.. _cmd-MQTTUNSUB:

:ref:`AT+MQTTUNSUB <MQTT-AT>`: Unsubscribe from MQTT Topics
--------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Unsubscribe the client from defined topics. This command can be called multiple times to unsubscribe from different topics.

**Command:**

::

    AT+MQTTUNSUB=<LinkID>,<"topic">[,<timeout_ms>]


**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.
- **<"topic">**: MQTT topic. Maximum length: 128 bytes.
- **<timeout_ms>**: timeout for the command. Unit: milliseconds. Range: [3000,60000]. Default: 15000 milliseconds.

Notes
^^^^^

- ``OK`` is returned after the unsubscribe completes.

.. _cmd-MQTTCLEAN:

:ref:`AT+MQTTCLEAN <MQTT-AT>`: Close MQTT Connections
------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Function:**

Close the MQTT connection and release the resource.

**Command:**

::

    AT+MQTTCLEAN=<LinkID>

**Response:**

::

    OK

Parameter
^^^^^^^^^^

- **<LinkID>**: only supports link ID 0 currently.

Notes
^^^^^

- After ``OK``, the client may still be releasing resources. Other MQTT commands return ``ERROR`` until that finishes. With :ref:`AT+SYSLOG=1 <cmd-SYSLOG>`, the error code is ``AT_MQTT_CLEANUP_IN_PROGRESS`` (0x6058).

.. _MQTTErrCod:

:ref:`MQTT AT Error Codes <MQTT-AT>`
--------------------------------------

When :ref:`AT+SYSLOG=1 <cmd-SYSLOG>` is enabled, AT reports MQTT errors in two messages:

- ``ERR CODE:0x<%08x>``: Returned synchronously when an MQTT command is executed. It means this command failed.
- ``+MQTTERR``: A :term:`URC` reported when the MQTT client generates ``MQTT_EVENT_ERROR``. It is generally asynchronous.

During one connection failure, both messages may appear. ``ERR CODE`` is the result of this command. ``+MQTTERR`` is the transport error or the broker connection refusal in that event.

+MQTTERR
^^^^^^^^

When ``MQTT_EVENT_ERROR`` occurs, AT generally outputs:

::

  +MQTTERR:<LinkID>,<error_type>,<connect_return_code>,<esp_tls_err>,<tls_err>,<cert_flags>,<sock_errno>

``<LinkID>`` and ``<error_type>`` are decimal. The other parameters are hexadecimal and start with ``0x``.

Parameters:

- **<LinkID>**: MQTT connection ID. Only supports link ID 0 currently.
- **<error_type>**: Error source.
- **<connect_return_code>**: Connect return code reported by the broker in CONNACK. ``0x0`` means the connection was accepted.
- **<esp_tls_err>**: TLS stack error code. Typically defined in `esp_err.h <https://github.com/espressif/esp-idf/blob/master/components/esp_common/include/esp_err.h>`_ and `esp_tls_errors.h <https://github.com/espressif/esp-idf/blob/master/components/esp-tls/esp_tls_errors.h>`_. ``0x0`` means no error at this layer.
- **<tls_err>**: TLS error code. Typically defined in `mbedtls/ssl.h <https://github.com/espressif/mbedtls/blob/master/include/mbedtls/ssl.h>`_. ``0x0`` means no TLS error.
- **<cert_flags>**: Certificate verification flags. Typically defined in `mbedtls/x509.h <https://github.com/espressif/mbedtls/blob/master/include/mbedtls/x509.h>`_. ``0x0`` means verification succeeded or was not performed.
- **<sock_errno>**: Socket errno. Typically defined in `errno.h <https://github.com/espressif/esp-lwip/blob/2.2.0-esp/src/include/lwip/errno.h>`_. ``0x0`` means no socket error.

``<error_type>`` values:

.. list-table::
  :header-rows: 1

  * - ``<error_type>``
    - Description
  * - 1
    - Transport error, including TCP, TLS, and socket errors. ``<connect_return_code>`` is ``0x0``
  * - 2
    - The broker refused the connection. ``<connect_return_code>`` is ``0x1`` to ``0x5``. ``<esp_tls_err>``, ``<tls_err>``, ``<cert_flags>``, and ``<sock_errno>`` are ``0x0``

``<connect_return_code>`` values:

.. list-table::
  :header-rows: 1

  * - ``<connect_return_code>``
    - Description
  * - 0x0
    - Connection accepted
  * - 0x1
    - Unacceptable protocol version
  * - 0x2
    - Identifier rejected
  * - 0x3
    - Server unavailable
  * - 0x4
    - Bad user name or password
  * - 0x5
    - Not authorized

ERR CODE
^^^^^^^^

When an MQTT command fails, AT returns this code synchronously. The MQTT Error code will be prompted as ``ERR CODE:0x<%08x>``.

.. list-table::
   :header-rows: 1
   :widths: 15 5

   * - Error Type
     - Error Code
   * - AT_MQTT_NO_CONFIGURED
     - 0x6001
   * - AT_MQTT_NOT_IN_CONFIGURED_STATE
     - 0x6002
   * - AT_MQTT_UNINITIATED_OR_ALREADY_CLEAN
     - 0x6003
   * - AT_MQTT_ALREADY_CONNECTED
     - 0x6004
   * - AT_MQTT_MALLOC_FAILED
     - 0x6005
   * - AT_MQTT_NULL_LINK
     - 0x6006
   * - AT_MQTT_NULL_PARAMTER
     - 0x6007
   * - AT_MQTT_PARAMETER_COUNTS_IS_WRONG
     - 0x6008
   * - AT_MQTT_TLS_CONFIG_ERROR
     - 0x6009
   * - AT_MQTT_PARAM_PREPARE_ERROR
     - 0x600A
   * - AT_MQTT_CLIENT_START_FAILED
     - 0x600B
   * - AT_MQTT_CLIENT_PUBLISH_FAILED
     - 0x600C
   * - AT_MQTT_CLIENT_SUBSCRIBE_FAILED
     - 0x600D
   * - AT_MQTT_CLIENT_UNSUBSCRIBE_FAILED
     - 0x600E
   * - AT_MQTT_CLIENT_DISCONNECT_FAILED
     - 0x600F
   * - AT_MQTT_LINK_ID_READ_FAILED
     - 0x6010
   * - AT_MQTT_LINK_ID_VALUE_IS_WRONG
     - 0x6011
   * - AT_MQTT_SCHEME_READ_FAILED
     - 0x6012
   * - AT_MQTT_SCHEME_VALUE_IS_WRONG
     - 0x6013
   * - AT_MQTT_CLIENT_ID_READ_FAILED
     - 0x6014
   * - AT_MQTT_CLIENT_ID_IS_NULL
     - 0x6015
   * - AT_MQTT_CLIENT_ID_IS_OVERLENGTH
     - 0x6016
   * - AT_MQTT_USERNAME_READ_FAILED
     - 0x6017
   * - AT_MQTT_USERNAME_IS_NULL
     - 0x6018
   * - AT_MQTT_USERNAME_IS_OVERLENGTH
     - 0x6019
   * - AT_MQTT_PASSWORD_READ_FAILED
     - 0x601A
   * - AT_MQTT_PASSWORD_IS_NULL
     - 0x601B
   * - AT_MQTT_PASSWORD_IS_OVERLENGTH
     - 0x601C
   * - AT_MQTT_CERT_KEY_ID_READ_FAILED
     - 0x601D
   * - AT_MQTT_CERT_KEY_ID_VALUE_IS_WRONG
     - 0x601E
   * - AT_MQTT_CA_ID_READ_FAILED
     - 0x601F
   * - AT_MQTT_CA_ID_VALUE_IS_WRONG
     - 0x6020
   * - AT_MQTT_CA_LENGTH_ERROR
     - 0x6021
   * - AT_MQTT_CA_READ_FAILED
     - 0x6022
   * - AT_MQTT_CERT_LENGTH_ERROR
     - 0x6023
   * - AT_MQTT_CERT_READ_FAILED
     - 0x6024
   * - AT_MQTT_KEY_LENGTH_ERROR
     - 0x6025
   * - AT_MQTT_KEY_READ_FAILED
     - 0x6026
   * - AT_MQTT_PATH_READ_FAILED
     - 0x6027
   * - AT_MQTT_PATH_IS_NULL
     - 0x6028
   * - AT_MQTT_PATH_IS_OVERLENGTH
     - 0x6029
   * - AT_MQTT_VERSION_READ_FAILED
     - 0x602A
   * - AT_MQTT_KEEPALIVE_READ_FAILED
     - 0x602B
   * - AT_MQTT_KEEPALIVE_IS_NULL
     - 0x602C
   * - AT_MQTT_KEEPALIVE_VALUE_IS_WRONG
     - 0x602D
   * - AT_MQTT_DISABLE_CLEAN_SESSION_READ_FAILED
     - 0x602E
   * - AT_MQTT_DISABLE_CLEAN_SESSION_VALUE_IS_WRONG
     - 0x602F
   * - AT_MQTT_LWT_TOPIC_READ_FAILED
     - 0x6030
   * - AT_MQTT_LWT_TOPIC_IS_NULL
     - 0x6031
   * - AT_MQTT_LWT_TOPIC_IS_OVERLENGTH
     - 0x6032
   * - AT_MQTT_LWT_MSG_READ_FAILED
     - 0x6033
   * - AT_MQTT_LWT_MSG_IS_NULL
     - 0x6034
   * - AT_MQTT_LWT_MSG_IS_OVERLENGTH
     - 0x6035
   * - AT_MQTT_LWT_QOS_READ_FAILED
     - 0x6036
   * - AT_MQTT_LWT_QOS_VALUE_IS_WRONG
     - 0x6037
   * - AT_MQTT_LWT_RETAIN_READ_FAILED
     - 0x6038
   * - AT_MQTT_LWT_RETAIN_VALUE_IS_WRONG
     - 0x6039
   * - AT_MQTT_HOST_READ_FAILED
     - 0x603A
   * - AT_MQTT_HOST_IS_NULL
     - 0x603B
   * - AT_MQTT_HOST_IS_OVERLENGTH
     - 0x603C
   * - AT_MQTT_PORT_READ_FAILED
     - 0x603D
   * - AT_MQTT_PORT_VALUE_IS_WRONG
     - 0x603E
   * - AT_MQTT_RECONNECT_READ_FAILED
     - 0x603F
   * - AT_MQTT_RECONNECT_VALUE_IS_WRONG
     - 0x6040
   * - AT_MQTT_TOPIC_READ_FAILED
     - 0x6041
   * - AT_MQTT_TOPIC_IS_NULL
     - 0x6042
   * - AT_MQTT_TOPIC_IS_OVERLENGTH
     - 0x6043
   * - AT_MQTT_DATA_READ_FAILED
     - 0x6044
   * - AT_MQTT_DATA_IS_NULL
     - 0x6045
   * - AT_MQTT_DATA_IS_OVERLENGTH
     - 0x6046
   * - AT_MQTT_QOS_READ_FAILED
     - 0x6047
   * - AT_MQTT_QOS_VALUE_IS_WRONG
     - 0x6048
   * - AT_MQTT_RETAIN_READ_FAILED
     - 0x6049
   * - AT_MQTT_RETAIN_VALUE_IS_WRONG
     - 0x604A
   * - AT_MQTT_PUBLISH_LENGTH_READ_FAILED
     - 0x604B
   * - AT_MQTT_PUBLISH_LENGTH_VALUE_IS_WRONG
     - 0x604C
   * - AT_MQTT_RECV_LENGTH_IS_WRONG
     - 0x604D
   * - AT_MQTT_CREATE_SEMA_FAILED
     - 0x604E
   * - AT_MQTT_CREATE_EVENT_GROUP_FAILED
     - 0x604F
   * - AT_MQTT_URI_PARSE_FAILED
     - 0x6050
   * - AT_MQTT_IN_DISCONNECTED_STATE
     - 0x6051
   * - AT_MQTT_HOSTNAME_VERIFY_FAILED
     - 0x6052
   * - AT_MQTT_CONN_TIMEOUT_READ_FAILED
     - 0x6053
   * - AT_MQTT_CONN_TIMEOUT_VALUE_IS_WRONG
     - 0x6054
   * - AT_MQTT_HOSTNAME_RESOLUTION_FAILED
     - 0x6055
   * - AT_MQTT_HOSTNAME_NO_VALID_IP
     - 0x6056
   * - AT_MQTT_CONNECT_TIMEOUT
     - 0x6057
   * - AT_MQTT_CLEANUP_IN_PROGRESS
     - 0x6058

``AT_MQTT_CREATE_SEMA_FAILED`` (0x604E) is reserved. The current firmware does not return this error code.

.. _MQTTNote:

:ref:`MQTT AT Notes <MQTT-AT>`
-------------------------------

- When the MQTT connection ends, it will prompt the message ``+MQTTDISCONNECTED:<LinkID>``.
- When the MQTT connection established, it will prompt the message ``+MQTTCONNECTED:<LinkID>,<scheme>,<"host">,port,<"path">,<reconnect>``.
- When the MQTT client generates ``MQTT_EVENT_ERROR``, it will prompt the :ref:`+MQTTERR <MQTTErrCod>` message. This message is generally asynchronous. The error code returned synchronously during MQTT command execution is ``ERR CODE`` in the same section.
