.. _MQTT-AT:

MQTT AT 命令集
================

:link_to_translation:`en:[English]`

- :ref:`介绍 <cmd-mqtt-intro>`
- :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`：设置 MQTT 用户属性
- :ref:`AT+MQTTLONGCLIENTID <cmd-MQTTLONGCLIENTID>`：设置 MQTT 客户端 ID
- :ref:`AT+MQTTLONGUSERNAME <cmd-MQTTLONGUSERNAME>`：设置 MQTT 登陆用户名
- :ref:`AT+MQTTLONGPASSWORD <cmd-MQTTLONGPASSWORD>`：设置 MQTT 登陆密码
- :ref:`AT+MQTTCONNCFG <cmd-MQTTCONNCFG>`：设置 MQTT 连接属性
- :ref:`AT+MQTTALPN <cmd-MQTTALPN>`：设置 MQTT 应用层协议协商 (ALPN)
- :ref:`AT+MQTTSNI <cmd-MQTTSNI>`：设置 MQTT 服务器名称指示 (SNI)
- :ref:`AT+MQTTCONN <cmd-MQTTCONN>`：连接 MQTT Broker
- :ref:`AT+MQTTPUB <cmd-MQTTPUB>`：发布 MQTT 消息（字符串）
- :ref:`AT+MQTTPUBRAW <cmd-MQTTPUBRAW>`：发布长 MQTT 消息
- :ref:`AT+MQTTSUB <cmd-MQTTSUB>`：订阅 MQTT Topic
- :ref:`AT+MQTTUNSUB <cmd-MQTTUNSUB>`：取消订阅 MQTT Topic
- :ref:`AT+MQTTCLEAN <cmd-MQTTCLEAN>`：断开 MQTT 连接
- :ref:`MQTT AT 错误码 <MQTTErrCod>`
- :ref:`MQTT AT 说明 <MQTTNote>`

.. _cmd-mqtt-intro:

介绍
------

.. important::
  - 当前，{IDF_TARGET_NAME} 系列 AT 固件支持 `MQTT 3.1.1 版本 <https://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.html>`_。
  - 默认的 AT 固件支持此页面下的所有 AT 命令。如果你不需要 {IDF_TARGET_NAME} 支持 MQTT 命令，请自行 :doc:`编译 ESP-AT 工程 <../Compile_and_Develop/How_to_clone_project_and_compile_it>`，在第五步配置工程里选择：

    - 禁用 ``Component config`` > ``AT`` > ``AT MQTT command support``

  - MQTT 连接本地 Broker 示例见 :doc:`MQTT AT 示例 <../AT_Command_Examples/MQTT_AT_Examples>`
  - MQTT 连接 AWS IoT 示例见 :doc:`MQTT 云连接 AT 示例 <../AT_Command_Examples/mqtt-at-examples-for-cloud>`

.. _cmd-MQTTUSERCFG:

:ref:`AT+MQTTUSERCFG <MQTT-AT>`：设置 MQTT 用户属性
-------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

配置 MQTT 用户属性

**命令：**

::

    AT+MQTTUSERCFG=<LinkID>,<scheme>,<"client_id">,<"username">,<"password">,<cert_key_ID>,<CA_ID>,<"path">

**响应：**

::

   OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<scheme>**：

   - 1: MQTT over TCP；
   - 2: MQTT over TLS（不校验证书）；
   - 3: MQTT over TLS（校验 server 证书）；
   - 4: MQTT over TLS（提供 client 证书）；
   - 5: MQTT over TLS（校验 server 证书并且提供 client 证书）；
   - 6: MQTT over WebSocket（基于 TCP）；
   - 7: MQTT over WebSocket Secure（基于 TLS，不校验证书）；
   - 8: MQTT over WebSocket Secure（基于 TLS，校验 server 证书）；
   - 9: MQTT over WebSocket Secure（基于 TLS，提供 client 证书）；
   - 10: MQTT over WebSocket Secure（基于 TLS，校验 server 证书并且提供 client 证书）。

- **<"client_id">**：MQTT 客户端 ID，最大长度：256 字节。
- **<"username">**：用户名，用于登陆 MQTT broker，最大长度：64 字节。
- **<"password">**：密码，用于登陆 MQTT broker，最大长度：64 字节。
- **<cert_key_ID>**：证书 ID，目前 ESP-AT 仅支持一套 cert 证书，参数为 0。
- **<CA_ID>**：CA ID，目前 ESP-AT 仅支持一套 CA 证书，参数为 0。
- **<"path">**：资源路径，最大长度：32 字节。

说明
^^^^

- 每条 AT 命令的总长度不能超过 256 字节。
- 如果你想使用自己的证书，运行时请使用 :ref:`AT+SYSMFG <cmd-SYSMFG>` 命令更新 MQTT 证书（具体步骤请参考 :ref:`AT+SYSMFG 命令示例 <sysmfg-pki>`，证书配置方法与 SSL 证书相同）。如果你想预烧录自己的证书，请参考 :doc:`../Compile_and_Develop/How_to_update_pki_config`。
- 如果 ``<scheme>`` 配置为 3、5、8、10，为了校验服务器的证书有效期，请在发送 :ref:`AT+MQTTCONN <cmd-MQTTCONN>` 命令前确保 {IDF_TARGET_NAME} 已获取到当前时间（你可以发送 :ref:`AT+CIPSNTPCFG <cmd-SNTPCFG>` 命令来配置 SNTP，获取当前时间，发送 :ref:`AT+CIPSNTPTIME? <cmd-SNTPT>` 命令查询当前时间）。
- 关于 TLS 协议版本配置：请参考 :ref:`修改 TLS 协议版本说明 <modify-tls-version>`。

.. _cmd-MQTTLONGCLIENTID:

:ref:`AT+MQTTLONGCLIENTID <MQTT-AT>`：设置 MQTT 客户端 ID
------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

设置 MQTT 客户端 ID

**命令：**

::

    AT+MQTTLONGCLIENTID=<LinkID>,<length>

**响应：**

::

    OK

    >

上述 :ref:`> 响应 <at-data-input>` 表示 AT 已准备好接收 MQTT 客户端 ID，此时你可以输入客户端 ID，当 AT 接收到的客户端 ID 长度达到 ``<length>`` 后，返回：

::

    OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<length>**：MQTT 客户端 ID 长度。范围：[1,1024]。

说明
^^^^

- :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 命令也可以设置 MQTT 客户端 ID，二者之间的差别包括：

   - :ref:`AT+MQTTLONGCLIENTID <cmd-MQTTLONGCLIENTID>` 命令可以用来设置相对较长的客户端 ID，因为 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 命令的长度受限；
   - 应在设置 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 后再使用 :ref:`AT+MQTTLONGCLIENTID <cmd-MQTTLONGCLIENTID>`。

.. _cmd-MQTTLONGUSERNAME:

:ref:`AT+MQTTLONGUSERNAME <MQTT-AT>`：设置 MQTT 登陆用户名
----------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

设置 MQTT 用户名

**命令：**

::

    AT+MQTTLONGUSERNAME=<LinkID>,<length>

**响应：**

::

    OK

    >

上述 :ref:`> 响应 <at-data-input>` 表示 AT 已准备好接收 MQTT 用户名，此时你可以输入 MQTT 用户名，当 AT 接收到的 MQTT 用户名长度达到 ``<length>`` 后，返回：

::

    OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<length>**：MQTT 用户名长度。范围：[1,1024]。

说明
^^^^

- :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 命令也可以设置 MQTT 用户名，二者之间的差别包括：

   - :ref:`AT+MQTTLONGUSERNAME <cmd-MQTTLONGUSERNAME>` 命令可以用来设置相对较长的用户名，因为 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 命令的长度受限。
   - 应在设置 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 后再使用 :ref:`AT+MQTTLONGUSERNAME <cmd-MQTTLONGUSERNAME>`。

.. _cmd-MQTTLONGPASSWORD:

:ref:`AT+MQTTLONGPASSWORD <MQTT-AT>`：设置 MQTT 登陆密码
------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

设置 MQTT 密码

**命令：**

::

    AT+MQTTLONGPASSWORD=<LinkID>,<length>

**响应：**

::

    OK

    >

上述 :ref:`> 响应 <at-data-input>` 表示 AT 已准备好接收 MQTT 密码，此时你可以输入 MQTT 密码，当 AT 接收到的 MQTT 密码长度达到 ``<length>`` 后，返回：

::

    OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<length>**：MQTT 密码长度。范围：[1,1024]。

说明
^^^^

- :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 命令也可以设置 MQTT 密码，二者之间的差别包括：

   - :ref:`AT+MQTTLONGPASSWORD <cmd-MQTTLONGPASSWORD>` 可以用来设置相对较长的密码，因为 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 命令的长度受限；
   - 应在设置 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 后再使用 :ref:`AT+MQTTLONGPASSWORD <cmd-MQTTLONGPASSWORD>`。

.. _cmd-MQTTCONNCFG:

:ref:`AT+MQTTCONNCFG <MQTT-AT>`：设置 MQTT 连接属性
-------------------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

设置 MQTT 连接属性

**命令：**

::

    AT+MQTTCONNCFG=<LinkID>,<keepalive>,<disable_clean_session>,<"lwt_topic">,<"lwt_msg">,<lwt_qos>,<lwt_retain>

**响应：**

::

   OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<keepalive>**：MQTT ping 超时时间，单位：秒。范围：[0,7200]。默认值：0，会被强制改为 120 秒。
- **<disable_clean_session>**：设置 MQTT 清理会话标志，有关该参数的更多信息请参考 MQTT 3.1.1 协议中的 `Clean Session <http://docs.oasis-open.org/mqtt/mqtt/v3.1.1/os/mqtt-v3.1.1-os.pdf>`_ 章节。

   - 0: 使能清理会话
   - 1: 禁用清理会话

- **<"lwt_topic">**：遗嘱 topic，最大长度：128 字节。
- **<"lwt_msg">**：遗嘱 message，最大长度：128 字节。
- **<lwt_qos>**：遗嘱 QoS，参数可选 0、1、2，默认值：0。
- **<lwt_retain>**：遗嘱 retain，参数可选 0 或 1，默认值：0。

说明
^^^^

- 设置此命令前，应先设置 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`。

.. _cmd-MQTTALPN:

:ref:`AT+MQTTALPN <MQTT-AT>`：设置 MQTT 应用层协议协商 (ALPN)
-------------------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

设置 MQTT 应用层协议协商 (ALPN)

**命令：**

::

    AT+MQTTALPN=<LinkID>,<alpn_counts>[,<"alpn">][,<"alpn">][,<"alpn">]

**响应：**

::

   OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<alpn_counts>**：<"alpn"> 参数个数。范围：[0,5]。

   - 0: 清除 MQTT ALPN 配置
   - [1,5]: 设置 MQTT ALPN 配置

- **<"alpn">**：字符串参数，表示 ClientHello 中的 ALPN，用户可以发送多个 ALPN 字段到服务器。

说明
^^^^

- 整条 AT 命令长度应小于 256 字节。
- 只有在 MQTT 基于 TLS 或 WSS 时，MQTT ALPN 字段才会生效。
- 应在设置 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 后再使用 :ref:`AT+MQTTALPN <cmd-MQTTALPN>`。

示例
^^^^

::

    AT+CWMODE=1
    AT+CWJAP="ssid","password"
    AT+CIPSNTPCFG=1,8,"ntp1.aliyun.com","ntp2.aliyun.com"
    AT+MQTTUSERCFG=0,5,"{IDF_TARGET_NAME}","espressif","1234567890",0,0,""
    AT+MQTTALPN=0,2,"mqtt-ca.cn","mqtt-ca.us"
    AT+MQTTCONN=0,"192.168.200.2",8883,1

.. _cmd-MQTTSNI:

:ref:`AT+MQTTSNI <MQTT-AT>`：设置 MQTT 服务器名称指示 (SNI)
-------------------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

设置 MQTT 服务器名称指示 (SNI)

**命令：**

::

    AT+MQTTSNI=<LinkID>,<"sni">

**响应：**

::

   OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<"sni">**：MQTT 服务器名称指示。你可以在 ClientHello 中将其发送到服务器。

说明
^^^^

- 整条 AT 命令长度应小于 256 字节。
- 只有在 MQTT 基于 TLS 或 WSS 时，MQTT SNI 字段才会生效。
- 应在设置 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>` 后再使用 :ref:`AT+MQTTSNI <cmd-MQTTSNI>`。

示例
^^^^

::

    AT+CWMODE=1
    AT+CWJAP="ssid","password"
    AT+CIPSNTPCFG=1,8,"ntp1.aliyun.com","ntp2.aliyun.com"
    AT+MQTTUSERCFG=0,5,"{IDF_TARGET_NAME}","espressif","1234567890",0,0,""
    AT+MQTTSNI=0,"my_specific_prefix.iot.my_aws_region.amazonaws.com"
    AT+MQTTCONN=0,"my_specific_prefix.iot.my_aws_region.amazonaws.com",8883,1

.. _cmd-MQTTCONN:

:ref:`AT+MQTTCONN <MQTT-AT>`：连接 MQTT Broker
--------------------------------------------------------

查询命令
^^^^^^^^

**功能：**

查询 {IDF_TARGET_NAME} 设备已连接的 MQTT broker

**命令：**

::

    AT+MQTTCONN?

**响应：**

::

    +MQTTCONN:<LinkID>,<state>,<scheme>,<"host">,<port>,<"path">,<reconnect>
    OK

设置命令
^^^^^^^^

**功能：**

连接 MQTT Broker

**命令：**

::

    AT+MQTTCONN=<LinkID>,<"host">,<port>,<reconnect>[,<timeout_ms>]

**响应：**

::

    OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<"host">**：MQTT broker 域名，最大长度：128 字节。
- **<port>**：MQTT broker 端口，最大端口：65535。
- **<"path">**：资源路径，最大长度：32 字节。
- **<reconnect>**：

   - 0: MQTT 不自动重连。如果 MQTT 建立连接后又断开，则无法再次使用本命令重新建立连接，你需要先发送 :ref:`AT+MQTTCLEAN=0 <cmd-MQTTCLEAN>` 命令清理信息，重新配置参数，再建立新的连接。
   - 1: MQTT 自动重连，会消耗较多的内存资源。

- **<timeout_ms>**：超时时间，单位：毫秒。范围：[3000,60000]。默认值：15000 毫秒。
- **<state>**：MQTT 状态：

   - 0: MQTT 未初始化；
   - 1: 已设置 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`；
   - 2: 已设置 :ref:`AT+MQTTCONNCFG <cmd-MQTTCONNCFG>`；
   - 3: 连接已断开；
   - 4: 已建立连接；
   - 5: 已连接，但未订阅 topic；
   - 6: 已连接，已订阅过 topic。

- **<scheme>**：

   - 1: MQTT over TCP；
   - 2: MQTT over TLS（不校验证书）；
   - 3: MQTT over TLS（校验 server 证书）；
   - 4: MQTT over TLS（提供 client 证书）；
   - 5: MQTT over TLS（校验 server 证书并且提供 client 证书）；
   - 6: MQTT over WebSocket（基于 TCP）；
   - 7: MQTT over WebSocket Secure（基于 TLS，不校验证书）；
   - 8: MQTT over WebSocket Secure（基于 TLS，校验 server 证书）；
   - 9: MQTT over WebSocket Secure（基于 TLS，提供 client 证书）；
   - 10: MQTT over WebSocket Secure（基于 TLS，校验 server 证书并且提供 client 证书）。

说明
^^^^

- 返回 ``ERROR`` 后，不再上报该次连接的 ``+MQTTCONNECTED``。

.. _cmd-MQTTPUB:

:ref:`AT+MQTTPUB <MQTT-AT>`：发布 MQTT 消息（字符串）
---------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

通过 topic 发布 MQTT **字符串** 消息。如果你发布消息的数据量相对较多，已经超过了单条 AT 命令的长度阈值 ``256`` 字节，请使用 :ref:`AT+MQTTPUBRAW <cmd-MQTTPUBRAW>` 命令。

**命令：**

::

    AT+MQTTPUB=<LinkID>,<"topic">,<"data">,<qos>,<retain>[,<timeout_ms>]

**响应：**

::

    OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<"topic">**：MQTT topic，最大长度：128 字节。
- **<data>**：MQTT 字符串消息。
- **<qos>**：发布消息的 QoS，参数可选 0、1、或 2，默认值：0。
- **<retain>**：发布 retain。
- **<timeout_ms>**：超时时间，单位：毫秒。范围：[3000,60000]。默认值：15000 毫秒。

说明
^^^^

- 每条 AT 命令的总长度不能超过 256 字节。
- 本命令不能发送数据 ``\0``，若需要发送该数据，请使用 :ref:`AT+MQTTPUBRAW <cmd-MQTTPUBRAW>` 命令。
- ``OK`` 在本次发布完成后返回。

示例
^^^^

::

    AT+CWMODE=1
    AT+CWJAP="ssid","password"
    AT+MQTTUSERCFG=0,1,"{IDF_TARGET_NAME}","espressif","1234567890",0,0,""
    AT+MQTTCONN=0,"192.168.10.234",1883,0
    AT+MQTTPUB=0,"topic","\"{\"timestamp\":\"20201121085253\"}\"",0,0  // 发送此命令时，请注意特殊字符是否需要转义。

.. _cmd-MQTTPUBRAW:

:ref:`AT+MQTTPUBRAW <MQTT-AT>`：发布长 MQTT 消息
------------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

通过 topic 发布长 MQTT 消息。如果你发布消息的数据量相对较少，不大于单条 AT 命令的长度阈值 ``256`` 字节，也可以使用 :ref:`AT+MQTTPUB <cmd-MQTTPUB>` 命令。

**命令：**

::

    AT+MQTTPUBRAW=<LinkID>,<"topic">,<length>,<qos>,<retain>[,<timeout_ms>]

**响应：**

::

    OK
    >

:ref:`> 响应 <at-data-input>` 表示 AT 准备好接收串口数据，此时你可以输入数据，当数据长度达到参数 ``<length>`` 的值时，数据传输开始。

若传输成功，则 AT 返回：

::

    +MQTTPUB:OK

若传输失败，则 AT 返回：

::

    +MQTTPUB:FAIL

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<"topic">**：MQTT topic，最大长度：128 字节。
- **<length>**：MQTT 消息长度，不同 {IDF_TARGET_NAME} 设备的最大长度受到可利用内存的限制。
- **<qos>**：发布消息的 QoS，参数可选 0、1、或 2，默认值：0。
- **<retain>**：发布 retain。
- **<timeout_ms>**：超时时间，单位：毫秒。范围：[3000,60000]。默认值：15000 毫秒。

说明
^^^^

- ``<length>`` 须大于 0。
- ``+MQTTPUB:OK`` 在本次发布完成后返回。

.. _cmd-MQTTSUB:

:ref:`AT+MQTTSUB <MQTT-AT>`：订阅 MQTT Topic
--------------------------------------------------------

查询命令
^^^^^^^^

**功能：**

查询已订阅的 topic

**命令：**

::

    AT+MQTTSUB?


**响应：**

::

    +MQTTSUB:<LinkID>,<state>,<"topic1">,<qos>
    +MQTTSUB:<LinkID>,<state>,<"topic2">,<qos>
    +MQTTSUB:<LinkID>,<state>,<"topic3">,<qos>
    ...
    OK

设置命令
^^^^^^^^

**功能：**

订阅指定 MQTT topic 的指定 QoS，支持订阅多个 topic（本地最多记录 10 个 topic，用于查询及断线重连后自动重新订阅）。

**命令：**

::

    AT+MQTTSUB=<LinkID>,<"topic">,<qos>[,<timeout_ms>]


**响应：**

::

    OK

当 AT 接收到已订阅的 topic 的 MQTT 消息时，返回：

::

    +MQTTSUBRECV:<LinkID>,<"topic">,<data_length>,data

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<state>**：MQTT 状态：

   - 0: MQTT 未初始化；
   - 1: 已设置 :ref:`AT+MQTTUSERCFG <cmd-MQTTUSERCFG>`；
   - 2: 已设置 :ref:`AT+MQTTCONNCFG <cmd-MQTTCONNCFG>`；
   - 3: 连接已断开；
   - 4: 已建立连接；
   - 5: 已连接，但未订阅 topic；
   - 6: 已连接，已订阅过 MQTT topic。

- **<"topic">**：订阅的 topic。
- **<qos>**：订阅的 QoS。
- **<timeout_ms>**：超时时间，单位：毫秒。范围：[3000,60000]。默认值：15000 毫秒。

说明
^^^^

- 由于广域网每个路由节点的 MTU 限制或流量策略管理等，MQTT broker 发送的一条消息，最终可能会被分为多个消息发给 {IDF_TARGET_NAME} 设备，因此 {IDF_TARGET_NAME} 可能会收到多条 ``+MQTTSUBRECV`` 消息。
- ``OK`` 在本次订阅完成后返回。
- ESP-AT 在本地最多记录 10 个已订阅的 topic，用于 ``AT+MQTTSUB?`` 查询以及断线重连后自动重新订阅。超过 10 个 topic 时，AT 仍会向 broker 发起订阅并在当前连接下上报 ``+MQTTSUBRECV`` 消息，但超出部分不会出现在 ``AT+MQTTSUB?`` 结果中，也不会在断线重连后自动重新订阅。
- 在 ``+MQTTSUBRECV:<LinkID>,<"topic">,<data_length>,data`` 中，``data`` 为长度严格等于 ``<data_length>`` 的原始字节数据（可能包含 ``\0``、``\r`` 或 ``\n``），末尾紧跟 ``\r\n``。主机端应解析到 ``<data_length>`` 后的逗号后按 ``<data_length>`` 精确读取原始字节，而不要按 ``\r\n`` 切行。
- 若 {IDF_TARGET_NAME} 设备收到一条 MQTT 消息，且消息长度超过 1024 字节（包括 MQTT 报头和 MQTT 有效载荷），也会被分为多条 ``+MQTTSUBRECV`` 消息。此时，你可以通过下面方式增加 MQTT 缓冲区来避免此情况。

  - ``./build.py menuconfig`` > ``Component config`` > ``ESP-MQTT Configurations`` > ``MQTT Using custom configurations``
  - ``./build.py menuconfig`` > ``Component config`` > ``ESP-MQTT Configurations`` > ``MQTT Using custom configurations`` > ``Default MQTT Buffer Size`` > ``1460``

.. _cmd-MQTTUNSUB:

:ref:`AT+MQTTUNSUB <MQTT-AT>`：取消订阅 MQTT Topic
--------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

客户端取消订阅指定 topic，可多次调用本命令，以取消订阅不同的 topic。

**命令：**

::

    AT+MQTTUNSUB=<LinkID>,<"topic">[,<timeout_ms>]


**响应：**

::

    OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。
- **<"topic">**：MQTT topic，最大长度：128 字节。
- **<timeout_ms>**：超时时间，单位：毫秒。范围：[3000,60000]。默认值：15000 毫秒。

说明
^^^^

- ``OK`` 在本次取消订阅完成后返回。

.. _cmd-MQTTCLEAN:

:ref:`AT+MQTTCLEAN <MQTT-AT>`：断开 MQTT 连接
------------------------------------------------------------

设置命令
^^^^^^^^

**功能：**

断开 MQTT 连接，释放资源。

**命令：**

::

    AT+MQTTCLEAN=<LinkID>

**响应：**

::

    OK

参数
^^^^

- **<LinkID>**：当前仅支持 link ID 0。

说明
^^^^

- 返回 ``OK`` 后，客户端资源可能仍在释放。完成前，其它 MQTT 命令返回 ``ERROR``。启用 :ref:`AT+SYSLOG=1 <cmd-SYSLOG>` 时，错误码为 ``AT_MQTT_CLEANUP_IN_PROGRESS`` (0x6058)。

.. _MQTTErrCod:

:ref:`MQTT AT 错误码 <MQTT-AT>`
-------------------------------------

启用 :ref:`AT+SYSLOG=1 <cmd-SYSLOG>` 后，AT 用两种消息报告 MQTT 错误：

- ``ERR CODE:0x<%08x>``：执行 MQTT 命令时同步返回，表示该命令执行失败。
- ``+MQTTERR``：MQTT 客户端产生 ``MQTT_EVENT_ERROR`` 事件时上报的 :term:`URC`，一般是异步的。

同一次连接失败中，两条消息可能先后出现。``ERR CODE`` 是这条命令的执行结果，``+MQTTERR`` 是该事件中的传输层错误或 Broker 拒绝连接。

+MQTTERR
^^^^^^^^

``MQTT_EVENT_ERROR`` 事件产生时，AT 一般会输出：

::

  +MQTTERR:<LinkID>,<error_type>,<connect_return_code>,<esp_tls_err>,<tls_err>,<cert_flags>,<sock_errno>

``<LinkID>`` 和 ``<error_type>`` 以十进制输出。其余参数以 ``0x`` 开头的十六进制输出。

参数：

- **<LinkID>**：MQTT 连接 ID。当前仅支持 link ID 0。
- **<error_type>**：错误来源。
- **<connect_return_code>**：Broker 在 CONNACK 中返回的连接返回码。``0x0`` 表示连接已接受。
- **<esp_tls_err>**：TLS 协议栈错误码，通常定义在 `esp_err.h <https://github.com/espressif/esp-idf/blob/master/components/esp_common/include/esp_err.h>`_ 和 `esp_tls_errors.h <https://github.com/espressif/esp-idf/blob/master/components/esp-tls/esp_tls_errors.h>`_ 中。``0x0`` 表示该层无错误。
- **<tls_err>**：TLS 错误码，通常定义在 `mbedtls/ssl.h <https://github.com/espressif/mbedtls/blob/master/include/mbedtls/ssl.h>`_ 中。``0x0`` 表示无 TLS 错误。
- **<cert_flags>**：证书校验标志，通常定义在 `mbedtls/x509.h <https://github.com/espressif/mbedtls/blob/master/include/mbedtls/x509.h>`_ 中。``0x0`` 表示校验成功或未执行校验。
- **<sock_errno>**：套接字 errno，通常定义在 `errno.h <https://github.com/espressif/esp-lwip/blob/2.2.0-esp/src/include/lwip/errno.h>`_ 中。``0x0`` 表示无套接字错误。

``<error_type>`` 取值：

.. list-table::
  :header-rows: 1

  * - ``<error_type>``
    - 说明
  * - 1
    - 传输层错误，包括 TCP、TLS 和套接字错误。``<connect_return_code>`` 为 ``0x0``
  * - 2
    - Broker 拒绝连接。``<connect_return_code>`` 为 ``0x1`` 至 ``0x5``。``<esp_tls_err>``、``<tls_err>``、``<cert_flags>``、``<sock_errno>`` 为 ``0x0``

``<connect_return_code>`` 取值：

.. list-table::
  :header-rows: 1

  * - ``<connect_return_code>``
    - 说明
  * - 0x0
    - 连接已接受
  * - 0x1
    - 协议版本不可接受
  * - 0x2
    - 客户端标识符被拒绝
  * - 0x3
    - 服务器不可用
  * - 0x4
    - 用户名或密码错误
  * - 0x5
    - 未授权

ERR CODE
^^^^^^^^

执行 MQTT 命令失败时，AT 同步返回该错误码。MQTT 错误码以 ``ERR CODE:0x<%08x>`` 形式打印。

.. list-table::
   :header-rows: 1
   :widths: 15 5

   * - 错误类型
     - 错误码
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

``AT_MQTT_CREATE_SEMA_FAILED`` (0x604E) 为保留值，当前固件不会返回该错误码。

.. _MQTTNote:

:ref:`MQTT AT 说明 <MQTT-AT>`
-------------------------------

- 当 MQTT 连接断开时，会提示 ``+MQTTDISCONNECTED:<LinkID>`` 消息。
- 当 MQTT 连接建立时，会提示 ``+MQTTCONNECTED:<LinkID>,<scheme>,<"host">,port,<"path">,<reconnect>`` 消息。
- 当 MQTT 客户端产生 ``MQTT_EVENT_ERROR`` 事件时，会提示 :ref:`+MQTTERR <MQTTErrCod>` 消息。该消息一般是异步的。执行 MQTT 命令时同步返回的错误码是同一节中的 ``ERR CODE``。
