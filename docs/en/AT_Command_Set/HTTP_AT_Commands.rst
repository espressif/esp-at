.. _HTTP-AT:

HTTP AT Commands
================

:link_to_translation:`zh_CN:[中文]`

- :ref:`Introduction <cmd-http-intro>`
- :ref:`AT+HTTPCLIENT <cmd-HTTPCLIENT>`: Send HTTP Client Request.
- :ref:`AT+HTTPGETSIZE <cmd-HTTPGETSIZE>`: Get HTTP Resource Size.
- :ref:`AT+HTTPCGET <cmd-HTTPCGET>`: Get HTTP Resource.
- :ref:`AT+HTTPCPOST <cmd-HTTPCPOST>`: Post HTTP data of specified length.
- :ref:`AT+HTTPCPUT <cmd-HTTPCPUT>`: Put HTTP data of specified length.
- :ref:`AT+HTTPURLCFG <cmd-HTTPURLCFG>`: Set or get long HTTP URL.
- :ref:`AT+HTTPCHEAD <cmd-HTTPCHEAD>`: Set or query HTTP request headers.
- :ref:`AT+HTTPCFG <cmd-HTTPCFG>`: Set HTTP Client Configuration.
- :ref:`AT+HTTPCSNI <cmd-HTTPCSNI>`: Query or set HTTP Server Name Indication (SNI).
- :ref:`HTTP AT Error Codes <cmd-HTTPErrCode>`

.. _cmd-http-intro:

Introduction
------------

.. important::
  The default AT firmware supports all the AT commands mentioned on this page. If you don't need {IDF_TARGET_NAME} to support HTTP commands, you can compile the ESP-AT project by following the steps in :doc:`Compile ESP-AT Project Locally <../Compile_and_Develop/How_to_clone_project_and_compile_it>` documentation. In step 5 of the project configuration, make the following selections:

  - Disable ``Component config`` > ``AT`` > ``AT http command support``

.. _cmd-HTTPCLIENT:

:ref:`AT+HTTPCLIENT <HTTP-AT>`: Send HTTP Client Request
------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+HTTPCLIENT=<opt>,<content-type>,<"url">,[<"host">],[<"path">],<transport_type>[,<"data">][,<"http_req_header">][,<"http_req_header">][...]

**Response:**

::

    +HTTPCLIENT:<size>,<data>

    OK

Parameters
^^^^^^^^^^

- **<opt>**: method of HTTP client request.

   - 1: HEAD
   - 2: GET
   - 3: POST
   - 4: PUT
   - 5: DELETE

- **<content-type>**: data type of HTTP client request.

   - 0: ``application/x-www-form-urlencoded``
   - 1: ``application/json``
   - 2: ``multipart/form-data``
   - 3: ``text/xml``

- **<"url">**: HTTP URL. The parameter can override the ``<"host">`` and ``<"path">`` parameters if they are null.
- **<"host">**: domain name or IP address.
- **<"path">**: HTTP Path.
- **<transport_type>**: HTTP Client transport type. Default: 1.

   - 1: ``HTTP_TRANSPORT_OVER_TCP``
   - 2: ``HTTP_TRANSPORT_OVER_SSL``

- **<"data">**: If ``<opt>`` is a POST request, this parameter holds the data you send to the HTTP server. If not, this parameter does not exist, which means there is no need to input a comma to indicate this parameter.
- **<"http_req_header">**: you can send more than one request header to the server.

Notes
^^^^^
- If the length of the entire command containing the URL exceeds 256 bytes, please use the :ref:`AT+HTTPURLCFG <cmd-HTTPURLCFG>` command to preset the URL first, and then set the ``<"url">`` parameter of this command to ``""``.
- If the ``url`` parameter is not null, HTTP client will use it and ignore the ``host`` parameter and ``path`` parameter; If the ``url`` parameter is omitted or null string, HTTP client will use ``host`` parameter and ``path`` parameter.
- In some released firmware, HTTP client commands are not supported (see :doc:`../Compile_and_Develop/esp-at_firmware_differences`), but you can enable it by ``./build.py menuconfig`` > ``Component config`` > ``AT`` > ``AT http command support`` and build the project (see :doc:`../Compile_and_Develop/How_to_clone_project_and_compile_it`).
- The command does not support redirection. After getting the status code 301 (permanent redirection) or 302 (temporary redirection) from the server, AT will not automatically redirect to the new URL address. You can use some tools to get the actual URL, and then access it using this command.
- If the length of the entire command containing the ``<"data">`` exceeds 256 bytes, please use the :ref:`AT+HTTPCPOST <cmd-HTTPCPOST>` command.
- To set more HTTP request headers, use the :ref:`AT+HTTPCHEAD <cmd-HTTPCHEAD>` command.
- Some HTTPS servers require the client to send the SNI extension during the TLS handshake. Configure SNI with :ref:`AT+HTTPCSNI <cmd-HTTPCSNI>` before sending the HTTP request. Typically, the SNI value is the domain name of the server.

Example
^^^^^^^^

::

    // HEAD Request
    AT+HTTPCLIENT=1,0,"http://httpbin.org/get","httpbin.org","/get",1

    // GET Request
    AT+HTTPCLIENT=2,0,"http://httpbin.org/get","httpbin.org","/get",1

    // POST Request
    AT+HTTPCLIENT=3,0,"http://httpbin.org/post","httpbin.org","/post",1,"field1=value1&field2=value2"


.. _cmd-HTTPGETSIZE:

:ref:`AT+HTTPGETSIZE <HTTP-AT>`: Get HTTP Resource Size
-----------------------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+HTTPGETSIZE=<"url">[,<tx size>][,<rx size>][,<timeout>]

**Response:**

::

    +HTTPGETSIZE:<size>

    OK

Parameters
^^^^^^^^^^
- **<"url">**: HTTP URL. It is a string parameter and should be enclosed with quotes.
- **<tx size>**: HTTP send buffer size. Unit: byte. Default: 2048. Range: [0,10240].
- **<rx size>**: HTTP receive buffer size. Unit: byte. Default: 2048. Range: [0,10240].
- **<timeout>**: Network timeout. Unit: millisecond. Default: 5000. Range: [0,180000].
- **<size>**: HTTP resource size.

Note
^^^^^

- If the length of the entire command containing the URL exceeds 256 bytes, please use the :ref:`AT+HTTPURLCFG <cmd-HTTPURLCFG>` command to preset the URL first, and then set the ``<"url">`` parameter of this command to ``""``.
- To set HTTP request headers, use the :ref:`AT+HTTPCHEAD <cmd-HTTPCHEAD>` command to set them.

Example
^^^^^^^^

::

    AT+HTTPGETSIZE="http://www.baidu.com/img/bdlogo.gif"

.. _cmd-HTTPCGET:

:ref:`AT+HTTPCGET <HTTP-AT>`: Get HTTP Resource
-----------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+HTTPCGET=<"url">[,<tx size>][,<rx size>][,<timeout>]

**Response:**

::

    +HTTPCGET:<size>,<data>
    OK

Parameters
^^^^^^^^^^
- **<"url">**: HTTP URL. It is a string parameter and should be enclosed with quotes.
- **<tx size>**: HTTP send buffer size. Unit: byte. Default: 2048. Range: [0,10240].
- **<rx size>**: HTTP receive buffer size. Unit: byte. Default: 2048. Range: [0,10240].
- **<timeout>**: Network timeout. Unit: millisecond. Default: 5000. Range: [0,180000].

Note
^^^^^

- If the length of the entire command containing the URL exceeds 256 bytes, please use the :ref:`AT+HTTPURLCFG <cmd-HTTPURLCFG>` command to preset the URL first, and then set the ``<"url">`` parameter of this command to ``""``.
- To set HTTP request headers, use the :ref:`AT+HTTPCHEAD <cmd-HTTPCHEAD>` command to set them.

.. _cmd-HTTPCPOST:

:ref:`AT+HTTPCPOST <HTTP-AT>`: Post HTTP data of specified length
------------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+HTTPCPOST=<"url">,<length>[,<http_req_header_cnt>][,<"http_req_header">..<"http_req_header">]

**Response:**

::

    OK

    >

The :ref:`> Response <at-data-input>` indicates that AT is ready for receiving serial data, and you can enter the data now. When the requirement of message length determined by the parameter ``<length>`` is met, the transmission starts.

If the transmission is successful, AT returns:

::

    [+HTTPCPOST:<size>,<data>]
    SEND OK

Otherwise, it returns:

::

    SEND FAIL

Parameters
^^^^^^^^^^
- **<"url">**: HTTP URL. It is a string parameter and should be enclosed with quotes.
- **<length>**: HTTP data length to POST. It must be greater than 0. The maximum length is equal to the system allocable heap size.
- **<http_req_header_cnt>**: the number of <"http_req_header"> parameters.
- **<"http_req_header">**: HTTP request header. You can send more than one request header to the server.
- **<size>**: length of the HTTP response data received in the current chunk. Unit: byte.
- **<data>**: HTTP response data.

Note
^^^^^

- If the length of the entire command containing the URL exceeds 256 bytes, please use the :ref:`AT+HTTPURLCFG <cmd-HTTPURLCFG>` command to preset the URL first, and then set the ``<"url">`` parameter of this command to ``""``.
- the default type of ``content-type`` is ``application/x-www-form-urlencoded`` for this command.
- To set HTTP request headers, use the :ref:`AT+HTTPCHEAD <cmd-HTTPCHEAD>` command to set them.
- If the server returns a response body, AT outputs one or more ``+HTTPCPOST:<size>,<data>`` chunks before ``SEND OK``. ``<data>`` is exactly ``<size>`` raw bytes and may contain ``\r`` or ``\n``; read ``<size>`` bytes after the comma instead of splitting on ``\r\n``. The maximum length of each chunk is determined by ``CONFIG_AT_HTTP_RX_BUFFER_SIZE`` (``./build.py menuconfig`` > ``Component config`` > ``AT`` > ``Default HTTP RX buffer size``, default: 2048 bytes).
- Performance optimization: This command uses short connections. It establishes a new connection for each request (HTTPS requires an SSL handshake). For low latency, it is recommended to use :ref:`AT+CIPSTART <cmd-START>` to establish a persistent connection. Construct HTTP request packets with the MCU and send them via :ref:`AT+CIPSEND <cmd-SEND>`. This avoids repeated handshake overhead.
- Memory management: This command creates and closes a connection each time, which generates TIME_WAIT state and occupies memory. If the minimum heap space keeps decreasing, you can optimize it in the following ways:

  - Reduce TCP Maximum Segment Lifetime (MSL): ``./build.py menuconfig`` > ``Component config`` > ``LWIP`` > ``TCP`` > ``Maximum segment lifetime (MSL)``, then recompile the AT firmware. Note: Reducing MSL can shorten the duration of TIME_WAIT state, thereby releasing memory faster, but it cannot completely eliminate the TIME_WAIT state.
  - Use persistent TCP connections to avoid frequently creating and closing connections.

.. _cmd-HTTPCPUT:

:ref:`AT+HTTPCPUT <HTTP-AT>`: Put HTTP data of specified length
------------------------------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+HTTPCPUT=<"url">,<length>[,<http_req_header_cnt>][,<"http_req_header">..<"http_req_header">]

**Response:**

::

    OK

    >

The :ref:`> Response <at-data-input>` indicates that AT is ready for receiving serial data, and you can enter the data now. When the requirement of message length determined by the parameter ``<length>`` is met, the transmission starts.

If the transmission is successful, AT returns:

::

    [+HTTPCPUT:<size>,<data>]
    SEND OK

Otherwise, it returns:

::

    SEND FAIL

Parameters
^^^^^^^^^^
- **<"url">**: HTTP URL. It is a string parameter and should be enclosed with quotes.
- **<length>**: HTTP data length to PUT. It must be greater than 0. The maximum length is equal to the system allocable heap size.
- **<http_req_header_cnt>**: the number of <"http_req_header"> parameters.
- **<"http_req_header">**: HTTP request header. You can send more than one request header to the server.
- **<size>**: length of the HTTP response data received in the current chunk. Unit: byte.
- **<data>**: HTTP response data.

Note
^^^^^

- If the length of the entire command containing the URL exceeds 256 bytes, please use the :ref:`AT+HTTPURLCFG <cmd-HTTPURLCFG>` command to preset the URL first, and then set the ``<"url">`` parameter of this command to ``""``.
- To set HTTP request headers, use the :ref:`AT+HTTPCHEAD <cmd-HTTPCHEAD>` command to set them.
- If the server returns a response body, AT outputs one or more ``+HTTPCPUT:<size>,<data>`` chunks before ``SEND OK``. ``<data>`` is exactly ``<size>`` raw bytes and may contain ``\r`` or ``\n``; read ``<size>`` bytes after the comma instead of splitting on ``\r\n``. The maximum length of each chunk is determined by ``CONFIG_AT_HTTP_RX_BUFFER_SIZE`` (``./build.py menuconfig`` > ``Component config`` > ``AT`` > ``Default HTTP RX buffer size``, default: 2048 bytes).

.. _cmd-HTTPURLCFG:

:ref:`AT+HTTPURLCFG <HTTP-AT>`: Set or get long HTTP URL
---------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Command:**

::

    AT+HTTPURLCFG?

**Response:**

::

    [+HTTPURLCFG:<url length>,<data>]
    OK

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+HTTPURLCFG=<url length>

**Response:**

::

    OK

    >

This :ref:`> Response <at-data-input>` indicates that AT is ready for receiving serial data. You should enter the URL now, and when the URL length reaches the ``<url length>`` value, the system returns:

::

    SET OK

Parameters
^^^^^^^^^^
- **<url length>**: HTTP URL length. Unit: byte.

  - 0: Clean the HTTP URL configuration.
  - [8,8192]: Set the HTTP URL configuration.

- **<data>**: HTTP URL data.

.. _cmd-HTTPCHEAD:

:ref:`AT+HTTPCHEAD <HTTP-AT>`: Set or query HTTP Request Headers
-----------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Command:**

::

    AT+HTTPCHEAD?

**Response:**

::

    +HTTPCHEAD:<index>,<"req_header">

    OK

Set Command
^^^^^^^^^^^

**Command:**

::

    AT+HTTPCHEAD=<req_header_len>

**Response:**

::

    OK

    >

The :ref:`> Response <at-data-input>` indicates that AT is ready to receive AT command data. At this point, you can enter the HTTP request header (in the format of ``key: value``, no need to end with ``\r\n``). When the data length reaches the value of parameter ``<req_header_len>``, AT returns:

::

    OK

Parameters
^^^^^^^^^^
- **<index>**: Index value of HTTP request header.
- **<"req_header">**: HTTP request header.
- **<req_header_len>**: HTTP request header length. Unit: byte.

  - 0: Clear all set HTTP request headers.
  - Other values: Set a new HTTP request header.

Note
^^^^

- This command can only set one HTTP request header at a time, but it can be set multiple times to support multiple different HTTP request headers.
- The HTTP request headers configured by this command are global. Once set, all HTTP commands will carry these request headers.
- If the ``key`` in the HTTP request header set by this command is the same as that of other HTTP commands, the HTTP request header set by this command will be used.
- If the ``key`` is duplicated across multiple invocations of this command, the value from the last invocation will be used.

.. _cmd-HTTPCHEAD_example:

Example
^^^^^^^

::

    // Set the request header
    AT+HTTPCHEAD=18

    // After receiving the ">" symbol, enter the Range request header below to download only the first 256 bytes of the resource
    Range: bytes=0-255

    // Download HTTP resource
    AT+HTTPCGET="https://docs.espressif.com/projects/esp-at/en/latest/{IDF_TARGET_PATH_NAME}/index.html"

.. _cmd-HTTPCFG:

:ref:`AT+HTTPCFG <HTTP-AT>`: Set HTTP Client Configuration
----------------------------------------------------------

Set Command
^^^^^^^^^^^

**Command:**

::

  AT+HTTPCFG=<auth_mode>[,<pki_number>][,<ca_number>]


**Response:**

::

  OK

Parameters
^^^^^^^^^^

- **<auth_mode>**:

  - 0: No authentication, in this case, ``<pki_number>`` and ``<ca_number>`` parameters are not required;
  - 1: ESP-AT provides HTTP client certificate for HTTP server CA certificate verification;
  - 2: ESP-AT HTTP client loads CA certificate to verify the server's certificate;
  - 3: Mutual authentication.

- **<pki_number>**: Index of certificate and private key. If there is only one certificate and private key, the value should be 0.
- **<ca_number>**: Index of CA. If there is only one CA, the value should be 0.

Notes
^^^^^

- By default, AT firmware does not support HTTP certificate configuration. You can enable it via ``./build.py menuconfig`` > ``Component config`` > ``AT`` > ``AT http command support`` > ``AT HTTP authentication method``.
- The parameters configured by this command are global. Once set, all HTTP commands will share this configuration.
- If you want to use your own certificate at runtime, use the :ref:`AT+SYSMFG <cmd-SYSMFG>` command to update the HTTP certificate (for detailed steps, please refer to :ref:`AT+SYSMFG command examples <sysmfg-pki>`, the certificate configuration method is the same as SSL certificates). If you want to pre-burn your own certificate, please refer to :doc:`../Compile_and_Develop/How_to_update_pki_config`.
- If ``<auth_mode>`` is set to 2 or 3, to verify the validity period of the server certificate, please ensure that {IDF_TARGET_NAME} has obtained the current time before sending other HTTP commands. (You can configure SNTP and obtain the current time by sending the :ref:`AT+CIPSNTPCFG <cmd-SNTPCFG>` command, and query the current time by sending the :ref:`AT+CIPSNTPTIME? <cmd-SNTPT>` command.)

.. _cmd-HTTPCSNI:

:ref:`AT+HTTPCSNI <HTTP-AT>`: Query or Set HTTP Server Name Indication (SNI)
----------------------------------------------------------------------------

Query Command
^^^^^^^^^^^^^

**Function:**

Query the HTTP SNI configuration.

**Command:**

::

    AT+HTTPCSNI?

**Response:**

::

    +HTTPCSNI:<"sni">
    OK

Set Command
^^^^^^^^^^^

**Function:**

Set the HTTP SNI.

**Command:**

::

    AT+HTTPCSNI=<"sni">

**Response:**

::

    OK

Parameters
^^^^^^^^^^

- **<"sni">**: the Server Name Indication in ClientHello. Typically, this is the domain name of the HTTPS server.

Notes
^^^^^

- This configuration is global. Once set, all HTTP commands will share this SNI.
- If you want this configuration to take effect immediately, run this command before sending HTTPS requests.
- Some HTTPS servers require the client to support the SNI extension. If SNI is not set, the TLS handshake may fail.

Example
^^^^^^^

::

    AT+HTTPCSNI="httpbin.org"
    AT+HTTPCGET="https://httpbin.org/get"

.. _cmd-HTTPErrCode:

:ref:`HTTP AT Error Codes <HTTP-AT>`
------------------------------------

When :ref:`AT+SYSLOG=1 <cmd-SYSLOG>` is enabled, AT outputs error information if an HTTP client request fails.

+HTTPERR
^^^^^^^^

When an HTTP client request fails, AT generally outputs:

::

  +HTTPERR:<http_err>,<tls_err>,<cert_flags>,<sock_errno>

Parameters:

- **<http_err>**: HTTP/TLS stack error code. Typically defined in `esp_err.h <https://github.com/espressif/esp-idf/blob/master/components/esp_common/include/esp_err.h>`_ and `esp_tls_errors.h <https://github.com/espressif/esp-idf/blob/master/components/esp-tls/esp_tls_errors.h>`_. ``0`` means no error at this layer.
- **<tls_err>**: TLS error code. Typically defined in `mbedtls/ssl.h <https://github.com/espressif/mbedtls/blob/master/include/mbedtls/ssl.h>`_. ``0`` means no TLS error.
- **<cert_flags>**: Certificate verification flags. Typically defined in `mbedtls/x509.h <https://github.com/espressif/mbedtls/blob/master/include/mbedtls/x509.h>`_. ``0`` means verification succeeded or was not performed.
- **<sock_errno>**: Socket errno. Typically defined in `errno.h <https://github.com/espressif/esp-lwip/blob/2.2.0-esp/src/include/lwip/errno.h>`_. ``0`` means no socket error.

ERR CODE
^^^^^^^^

After the HTTP connection is established, if the HTTP server returns an error, AT generally outputs:

::

  ERR CODE:0x010a7xxx

Where ``01`` is the module identifier, ``0a`` indicates command execution failure, and ``7xxx`` is the HTTP error code. If ``xxx`` is a standard HTTP status code, it is the status code returned by the server; otherwise, it is an AT HTTP internal error code. The following table lists some HTTP error codes. For more status codes, see `RFC 2616 <https://datatracker.ietf.org/doc/html/rfc2616#section-6.1.1>`_.

.. list-table::
  :header-rows: 1

  * - HTTP Error Code (HTTP Status Code)
    - Description
  * - 0x7000
    - Connection Failed
  * - 0x7190 (400)
    - Bad Request
  * - 0x7191 (401)
    - Unauthorized
  * - 0x7192 (402)
    - Payment Required
  * - 0x7193 (403)
    - Forbidden
  * - 0x7194 (404)
    - Not Found
  * - 0x7195 (405)
    - Method Not Allowed
  * - 0x7196 (406)
    - Not Acceptable
  * - 0x7197 (407)
    - Proxy Authentication Required
  * - 0x7198 (408)
    - Request Timeout
  * - 0x7199 (409)
    - Conflict
  * - 0x719a (410)
    - Gone
  * - 0x719b (411)
    - Length Required
  * - 0x719c (412)
    - Precondition Failed
  * - 0x719d (413)
    - Request Entity Too Large
  * - 0x719e (414)
    - Request-URI Too Long
  * - 0x719f (415)
    - Unsupported Media Type
  * - 0x71a0 (416)
    - Requested Range Not Satisfiable
  * - 0x71a1 (417)
    - Expectation Failed
  * - 0x71f4 (500)
    - Internal Server Error
  * - 0x71f5 (501)
    - Not Implemented
  * - 0x71f6 (502)
    - Bad Gateway
  * - 0x71f7 (503)
    - Service Unavailable
  * - 0x71f8 (504)
    - Gateway Timeout
  * - 0x71f9 (505)
    - HTTP Version Not Supported
