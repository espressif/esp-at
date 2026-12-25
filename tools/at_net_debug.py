#!/usr/bin/env python
#
# SPDX-FileCopyrightText: 2024-2026 Espressif Systems (Shanghai) CO LTD
# SPDX-License-Identifier: Apache-2.0

import sys, os, argparse

def ESP_LOGE(x):
    print('\033[31m{}\033[0m'.format(x))

wlanif_c_file = 'wlanif.c'

# Find the debug snippet entry
at_snippet_pos_pattern = 'In this function, the hardware should be initialized.'
at_snippet_pos_offset = 8
at_net_debug_snippet = """
#include <inttypes.h>
#include "esp_log.h"
#include "sdkconfig.h"

#define IP4STR " (%d.%d.%d.%d %c %d.%d.%d.%d)"
#define IP4_VAL(addr) (addr)[0], (addr)[1], (addr)[2], (addr)[3]

#define IP6STR " (%x:%x:%x:%x:%x:%x:%x:%x %c %x:%x:%x:%x:%x:%x:%x:%x)"
#define IP6_H(addr, i) ((uint16_t)(addr)[(i) * 2] << 8 | (addr)[(i) * 2 + 1])
#define IP6_VAL(addr) IP6_H(addr, 0), IP6_H(addr, 1), IP6_H(addr, 2), IP6_H(addr, 3), IP6_H(addr, 4), IP6_H(addr, 5), IP6_H(addr, 6), IP6_H(addr, 7)

/* IPv4 and IPv6. IP fragments are not printed. */
typedef enum {
    IP_PROTO_ICMP  = 1,
    IP_PROTO_ICMP6 = 58,
    IP_PROTO_TCP   = 6,  // TCP or protocol based on TCP (SSL/HTTP/MQTT/WebSocket/etc)
    IP_PROTO_UDP   = 17, // UDP or protocol based on UDP (DHCP/DHCPv6/DNS/SNTP/mDNS/etc)
} ip_proto_t;

enum {
    NET_PROTO_IPV4 = 0x0800,
    NET_PROTO_IPV6 = 0x86DD,
};

#if (CONFIG_AT_NET_TCP_DEBUG || CONFIG_AT_NET_UDP_DEBUG) && (CONFIG_AT_NET_IPV4_DEBUG || CONFIG_AT_NET_IPV6_DEBUG)
static bool at_pkt_is_monitored(ip_proto_t type, uint16_t src_port, uint16_t dst_port, bool tx)
{
    if (type == IP_PROTO_TCP) {
#if CONFIG_AT_NET_TCP_DEBUG
        uint16_t tcp_ports[] = {CONFIG_AT_NET_TCP_DEBUG_PORT_LIST};
        if (tcp_ports[0] == 0) {
            return true;
        }
        for (int i = 0; i < (int)(sizeof(tcp_ports) / sizeof(tcp_ports[0])); ++i) {
            if (src_port == tcp_ports[i] || dst_port == tcp_ports[i]) {
                return true;
            }
        }
#endif
    } else if (type == IP_PROTO_UDP) {
#if CONFIG_AT_NET_UDP_DEBUG
        uint16_t udp_tx_ports[] = {CONFIG_AT_NET_UDP_DEBUG_TX_PORT_LIST};
        uint16_t udp_rx_ports[] = {CONFIG_AT_NET_UDP_DEBUG_RX_PORT_LIST};
        if (tx) {
            if (udp_tx_ports[0] == 0) {
                return true;
            }
            for (int i = 0; i < (int)(sizeof(udp_tx_ports) / sizeof(udp_tx_ports[0])); ++i) {
                if (src_port == udp_tx_ports[i] || dst_port == udp_tx_ports[i]) {
                    return true;
                }
            }
        } else {
            if (udp_rx_ports[0] == 0) {
                return true;
            }
            for (int i = 0; i < (int)(sizeof(udp_rx_ports) / sizeof(udp_rx_ports[0])); ++i) {
                if (src_port == udp_rx_ports[i] || dst_port == udp_rx_ports[i]) {
                    return true;
                }
            }
        }
#endif
    }

    return false;
}
#endif

#if CONFIG_AT_NET_IPV4_DEBUG || CONFIG_AT_NET_IPV6_DEBUG
static uint16_t at_rd16(const uint8_t *p)
{
    return ((uint16_t)p[0] << 8) | p[1];
}
#endif

#if CONFIG_AT_NET_TCP_DEBUG && (CONFIG_AT_NET_IPV4_DEBUG || CONFIG_AT_NET_IPV6_DEBUG)
static uint32_t at_rd32(const uint8_t *p)
{
    return ((uint32_t)p[0] << 24) | ((uint32_t)p[1] << 16) | ((uint32_t)p[2] << 8) | p[3];
}
#endif

#if CONFIG_AT_NET_TCP_DEBUG && (CONFIG_AT_NET_IPV4_DEBUG || CONFIG_AT_NET_IPV6_DEBUG)
static void at_log_tcp(bool v6, bool tx, uint32_t ip_tlen, const uint8_t *tcp, uint16_t l4_len, const uint8_t *src, const uint8_t *dst)
{
    uint16_t src_port;
    uint16_t dst_port;
    uint32_t seq;
    uint32_t ack;
    uint8_t tcp_hlen;
    uint8_t flags;
    uint16_t tcp_dlen;
    const uint8_t *local;
    const uint8_t *remote;
    char dir;

    if (l4_len < 20) {
        return;
    }
    tcp_hlen = ((tcp[12] & 0xF0) >> 4) * 4;
    if (tcp_hlen < 20 || tcp_hlen > l4_len) {
        return;
    }
    src_port = at_rd16(tcp);
    dst_port = at_rd16(tcp + 2);
    if (!at_pkt_is_monitored(IP_PROTO_TCP, src_port, dst_port, tx)) {
        return;
    }
    seq = at_rd32(tcp + 4);
    ack = at_rd32(tcp + 8);
    flags = tcp[13];
    tcp_dlen = l4_len - tcp_hlen;
    local = tx ? src : dst;
    remote = tx ? dst : src;
    dir = tx ? '>' : '<';

#if CONFIG_AT_NET_IPV6_DEBUG
    if (v6) {
        ESP_LOGI(tx ? "@@tcp6-tx" : "@@tcp6-rx", "IPL:%" PRIu32 ", S:%" PRIu32 ", A:%" PRIu32 ", SP:%u, DP:%u, F:0x%x, TDL:%u" IP6STR,
                 ip_tlen, seq, ack, src_port, dst_port, flags, tcp_dlen, IP6_VAL(local), dir, IP6_VAL(remote));
        return;
    }
#else
    (void)v6;
#endif
#if CONFIG_AT_NET_IPV4_DEBUG
    ESP_LOGI(tx ? "@@tcp-tx" : "@@tcp-rx", "IPL:%" PRIu32 ", S:%" PRIu32 ", A:%" PRIu32 ", SP:%u, DP:%u, F:0x%x, TDL:%u" IP4STR,
             ip_tlen, seq, ack, src_port, dst_port, flags, tcp_dlen, IP4_VAL(local), dir, IP4_VAL(remote));
#endif
}
#endif

#if CONFIG_AT_NET_UDP_DEBUG && (CONFIG_AT_NET_IPV4_DEBUG || CONFIG_AT_NET_IPV6_DEBUG)
static void at_log_udp(bool v6, bool tx, uint32_t ip_tlen, const uint8_t *udp, uint16_t l4_len, const uint8_t *src, const uint8_t *dst)
{
    uint16_t src_port;
    uint16_t dst_port;
    uint16_t udp_dlen;
    const uint8_t *local;
    const uint8_t *remote;
    char dir;

    if (l4_len < 8) {
        return;
    }
    src_port = at_rd16(udp);
    dst_port = at_rd16(udp + 2);
    if (!at_pkt_is_monitored(IP_PROTO_UDP, src_port, dst_port, tx)) {
        return;
    }
    udp_dlen = l4_len - 8; /* fixed length: 8 bytes for udp header */
    local = tx ? src : dst;
    remote = tx ? dst : src;
    dir = tx ? '>' : '<';

#if CONFIG_AT_NET_IPV6_DEBUG
    if (v6) {
        ESP_LOGI(tx ? "udp6-tx" : "udp6-rx", "IPL:%" PRIu32 ", SP:%u, DP:%u, UDL:%u" IP6STR,
                 ip_tlen, src_port, dst_port, udp_dlen, IP6_VAL(local), dir, IP6_VAL(remote));
        return;
    }
#else
    (void)v6;
#endif
#if CONFIG_AT_NET_IPV4_DEBUG
    ESP_LOGI(tx ? "udp-tx" : "udp-rx", "IPL:%" PRIu32 ", SP:%u, DP:%u, UDL:%u" IP4STR,
             ip_tlen, src_port, dst_port, udp_dlen, IP4_VAL(local), dir, IP4_VAL(remote));
#endif
}
#endif

#if CONFIG_AT_NET_ICMP_DEBUG && (CONFIG_AT_NET_IPV4_DEBUG || CONFIG_AT_NET_IPV6_DEBUG)
static void at_log_icmp(bool v6, bool tx, uint32_t ip_tlen, const uint8_t *icmp, uint16_t l4_len, const uint8_t *src, const uint8_t *dst)
{
    uint8_t type;
    uint8_t code;
    uint8_t echo_req;
    uint16_t icmp_dlen;
    uint16_t id;
    uint16_t seq;
    const char *kind;
    const uint8_t *local;
    const uint8_t *remote;
    char dir;

    if (l4_len < 8) {
        return;
    }
    type = icmp[0];
    code = icmp[1];
    echo_req = v6 ? 128 : 8; /* ICMPv6 Echo Request is 128; ICMPv4 Echo Request is 8 */
    if (code != 0 || (type != echo_req && type != (v6 ? 129 : 0))) {
        return;
    }
    icmp_dlen = l4_len - 8; /* fixed length: 8 bytes for echo request or echo reply */
    id = at_rd16(icmp + 4);
    seq = at_rd16(icmp + 6);
    kind = (type == echo_req) ? "Echo" : "Echo Reply";
    local = tx ? src : dst;
    remote = tx ? dst : src;
    dir = tx ? '>' : '<';

#if CONFIG_AT_NET_IPV6_DEBUG
    if (v6) {
        ESP_LOGI(tx ? "icmp6-tx" : "icmp6-rx", "%s, IPL:%" PRIu32 ", ID:0x%x, S:%u PDL:%u" IP6STR,
                 kind, ip_tlen, id, seq, icmp_dlen, IP6_VAL(local), dir, IP6_VAL(remote));
        return;
    }
#endif
#if CONFIG_AT_NET_IPV4_DEBUG
    ESP_LOGI(tx ? "icmp-tx" : "icmp-rx", "%s, IPL:%" PRIu32 ", ID:0x%x, S:%u PDL:%u" IP4STR,
             kind, ip_tlen, id, seq, icmp_dlen, IP4_VAL(local), dir, IP4_VAL(remote));
#endif
}
#endif

#if CONFIG_AT_NET_IPV4_DEBUG
static void at_print_ip4(struct pbuf *p, bool tx)
{
    uint8_t *ip4;
    uint8_t ip_proto;
    uint16_t ip_tlen;
    uint16_t ip_hlen;
    uint16_t ip_dlen;
    uint8_t *src_ip;
    uint8_t *dst_ip;

    /* p->payload: dst mac(6B) + src mac(6B) + proto type(2B) + ipv4 header(20B+) */
    if (p->tot_len < 14 + 20 || p->len < 14 + 20) {
        return;
    }
    ip4 = (uint8_t *)p->payload + 14;
    if ((*ip4 >> 4) != 4) {
        return;
    }
    /* Skip IPv4 fragments (MF flag or non-zero fragment offset). */
    if (at_rd16(ip4 + 6) & 0x3FFF) {
        return;
    }
    ip_proto = *(ip4 + 9);
    ip_tlen = at_rd16(ip4 + 2);
    ip_hlen = (*ip4 & 0x0F) * 4;
    if (ip_hlen < 20 || ip_tlen < ip_hlen || (uint32_t)ip_tlen > (uint32_t)(p->tot_len - 14) || (uint32_t)ip_hlen > (uint32_t)(p->len - 14)) {
        return;
    }
    ip_dlen = ip_tlen - ip_hlen;
    src_ip = ip4 + 12;
    dst_ip = ip4 + 16;

    switch (ip_proto) {
#if CONFIG_AT_NET_TCP_DEBUG
    case IP_PROTO_TCP:
        if ((uint32_t)ip_hlen + 20 > (uint32_t)(p->len - 14)) {
            return;
        }
        at_log_tcp(false, tx, ip_tlen, ip4 + ip_hlen, ip_dlen, src_ip, dst_ip);
        break;
#endif
#if CONFIG_AT_NET_UDP_DEBUG
    case IP_PROTO_UDP:
        if ((uint32_t)ip_hlen + 8 > (uint32_t)(p->len - 14)) {
            return;
        }
        at_log_udp(false, tx, ip_tlen, ip4 + ip_hlen, ip_dlen, src_ip, dst_ip);
        break;
#endif
#if CONFIG_AT_NET_ICMP_DEBUG
    case IP_PROTO_ICMP:
        if ((uint32_t)ip_hlen + 8 > (uint32_t)(p->len - 14)) {
            return;
        }
        at_log_icmp(false, tx, ip_tlen, ip4 + ip_hlen, ip_dlen, src_ip, dst_ip);
        break;
#endif
    default:
        break;
    }
}
#endif

#if CONFIG_AT_NET_IPV6_DEBUG
/* Walk Hop-by-Hop (0), Routing (43), Destination Options (60), and AH (51). Fragment (44) is not printed. */
static bool at_ip6_find_l4(const uint8_t *ip6, uint16_t readable, uint16_t frame_after_eth, uint8_t *proto, uint16_t *l4_off, uint32_t *ip_tlen, uint16_t *l4_len)
{
    uint32_t plen;
    uint32_t ip_end;
    uint8_t nxt;
    uint32_t off;
    int hop;

    if (readable < 40 || (ip6[0] >> 4) != 6) {
        return false;
    }
    plen = at_rd16(ip6 + 4);
    ip_end = 40 + plen;
    if ((uint32_t)frame_after_eth < ip_end) {
        return false;
    }
    nxt = ip6[6];
    off = 40;
    for (hop = 0; hop < 8; ++hop) {
        uint32_t need;

        if (nxt == IP_PROTO_TCP || nxt == IP_PROTO_UDP || nxt == IP_PROTO_ICMP6) {
            need = (nxt == IP_PROTO_TCP) ? 20 : 8;
            if (off + need > readable || off + need > ip_end) {
                return false;
            }
            *proto = nxt;
            *l4_off = (uint16_t)off;
            *ip_tlen = ip_end;
            *l4_len = (uint16_t)(ip_end - off);
            return true;
        }
        /* Skip Fragment (44), ESP (50), No Next Header (59), and any unsupported extension header. */
        if (nxt != 0 && nxt != 43 && nxt != 60 && nxt != 51) {
            return false;
        }
        if (off + 2 > readable) {
            return false;
        }
        {
            uint8_t hdrlen = ip6[off + 1];
            uint32_t elen = (nxt == 51) ? ((uint32_t)hdrlen + 2) * 4 : ((uint32_t)hdrlen + 1) * 8;
            if (elen < 8 || off + elen > readable || off + elen > ip_end) {
                return false;
            }
            nxt = ip6[off];
            off += elen;
        }
    }
    return false;
}

static void at_print_ip6(struct pbuf *p, bool tx)
{
    uint8_t *ip6;
    uint16_t readable;
    uint8_t proto;
    uint16_t l4_off;
    uint32_t ip_tlen;
    uint16_t l4_len;
    const uint8_t *l4;
    const uint8_t *src_ip;
    const uint8_t *dst_ip;

    if (p->len < 14 + 40 || p->tot_len < 14 + 40) {
        return;
    }
    ip6 = (uint8_t *)p->payload + 14;
    readable = p->len - 14;
    if (!at_ip6_find_l4(ip6, readable, p->tot_len - 14, &proto, &l4_off, &ip_tlen, &l4_len)) {
        return;
    }
    l4 = ip6 + l4_off;
    src_ip = ip6 + 8;
    dst_ip = ip6 + 24;

    switch (proto) {
#if CONFIG_AT_NET_TCP_DEBUG
    case IP_PROTO_TCP:
        at_log_tcp(true, tx, ip_tlen, l4, l4_len, src_ip, dst_ip);
        break;
#endif
#if CONFIG_AT_NET_UDP_DEBUG
    case IP_PROTO_UDP:
        at_log_udp(true, tx, ip_tlen, l4, l4_len, src_ip, dst_ip);
        break;
#endif
#if CONFIG_AT_NET_ICMP_DEBUG
    case IP_PROTO_ICMP6:
        at_log_icmp(true, tx, ip_tlen, l4, l4_len, src_ip, dst_ip);
        break;
#endif
    default:
        break;
    }
}
#endif

void at_print_pkt_info(void *buf, bool tx)
{
    struct pbuf *p;
    uint16_t net_proto;

    if (!buf) {
        return;
    }
    p = (struct pbuf *)buf;
#if CONFIG_AT_NET_IPV4_DEBUG || CONFIG_AT_NET_IPV6_DEBUG
    if (p->len < 14) {
        return;
    }
    /* dst mac(6B) + src mac(6B) + EtherType(2B) */
    net_proto = at_rd16((const uint8_t *)p->payload + 12);
#if CONFIG_AT_NET_IPV4_DEBUG
    if (net_proto == NET_PROTO_IPV4) {
        at_print_ip4(p, tx);
        return;
    }
#endif
#if CONFIG_AT_NET_IPV6_DEBUG
    if (net_proto == NET_PROTO_IPV6) {
        at_print_ip6(p, tx);
        return;
    }
#endif
    (void)net_proto;
#else
    (void)p;
    (void)tx;
#endif
}
"""

# Find the entry of outgoing packets
at_net_tx_pos_pattern_idf = 'if(q->next == NULL) {'
at_net_tx_pos_pattern_rtos = 'if (!netif_is_up(netif)) {'
at_net_tx_caller = """
    at_print_pkt_info(p, true);
"""

# Find the entry of netif tx returns
at_net_tx_ret_pos_pattern_v54_before = 'if (ret == ESP_OK) {'   # < v5.4
at_net_tx_ret_pos_pattern_v54_after = 'return ret;'             # >= v5.4
at_net_tx_ret_caller = """
    if (ret != ESP_OK) {
        ESP_LOGE("@@if-tx", "netif tx error, tot_len:%d len:%d ret: %d", p->tot_len, p->len, ret);
    }
"""

# Find the entry of incoming packets
at_net_rx_pos_pattern = '/* full packet send to tcpip_thread to process */'
at_net_rx_caller = """
    at_print_pkt_info(p, false);
"""

def at_findfile(start, name):
    for relpath, dirs, files in os.walk(start):
        if name in files:
            full_path = os.path.join(start, relpath, name)
            return os.path.normpath(os.path.abspath(full_path))
    return None

def at_sdkconfig_explicitly_disabled(data, key):
    enabled = False
    disabled = False
    for line in data.splitlines():
        stripped = line.strip()
        if stripped == '{}=y'.format(key):
            enabled = True
        elif stripped == '# {} is not set'.format(key) or stripped == '{}=n'.format(key):
            disabled = True
    if enabled:
        return False
    return disabled

def at_update_args_if_sdkconfig(args):
    args.no_tcp = True
    args.no_udp = True
    args.no_icmp = True

    with args.sdkconfig as f:
        data = f.read()

    args.no_ipv4 = at_sdkconfig_explicitly_disabled(data, 'CONFIG_AT_NET_IPV4_DEBUG')
    args.no_ipv6 = at_sdkconfig_explicitly_disabled(data, 'CONFIG_AT_NET_IPV6_DEBUG')

    # remove the duplicate lines
    dup_data = data.split('\n')
    uni_data = []
    for item in dup_data:
        if item not in uni_data or item.startswith('#'):
            uni_data.append(item)
    data = '\n'.join(uni_data)
    data = '[saved-args]' + data

    import configparser
    config = configparser.ConfigParser()
    config.optionxform = str
    config.read_string(data)

    for section in config.sections():
        for key, value in config.items(section):
            if key == 'CONFIG_AT_NET_TCP_DEBUG':
                args.no_tcp = False
            elif key == 'CONFIG_AT_NET_UDP_DEBUG':
                args.no_udp = False
            elif key == 'CONFIG_AT_NET_ICMP_DEBUG':
                args.no_icmp = False
            elif key == 'CONFIG_AT_NET_TCP_DEBUG_PORT_LIST':
                args.tcp_port = value.replace('"', '')
            elif key == 'CONFIG_AT_NET_UDP_DEBUG_TX_PORT_LIST':
                args.udp_tx_port = value.replace('"', '')
            elif key == 'CONFIG_AT_NET_UDP_DEBUG_RX_PORT_LIST':
                args.udp_rx_port = value.replace('"', '')
    return args

def at_restore_net_debug_if_config():
    import subprocess
    wlanif_path = at_findfile(os.getcwd(), wlanif_c_file)
    if not wlanif_path:
        raise Exception('No {} found in {}'.format(wlanif_c_file, os.getcwd()))

    has_patch = False
    with open(wlanif_path, 'rt') as f:
        data = f.read()
        if data.find('at_print_pkt_info') >= 0:
            wlanif_dir = os.path.dirname(wlanif_path)
            wlanif_name = os.path.basename(wlanif_path)
            has_patch = True
    if has_patch:
        cmd = 'cd {} && git restore {} && cd -'.format(wlanif_dir, wlanif_name)
        if subprocess.call(cmd, shell = True, stdout=subprocess.DEVNULL):
            raise Exception('restore failed: {}.'.format(cmd))

    return wlanif_path

def at_read_orig_wlanif(wlanif_path, cur_data):
    import subprocess
    if cur_data.find('at_print_pkt_info') < 0:
        return cur_data

    wlanif_dir = os.path.dirname(wlanif_path)
    wlanif_name = os.path.basename(wlanif_path)
    res = subprocess.run(
        ['git', '-C', wlanif_dir, 'show', ':./{}'.format(wlanif_name)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if res.returncode == 0:
        return res.stdout

    at_restore_net_debug_if_config()
    with open(wlanif_path, 'rt') as f:
        return f.read()

def at_sanitize_port_list(name, port_str):
    ports = []
    for item in port_str.split(','):
        token = item.strip()
        if not token:
            continue
        try:
            port = int(token, 10)
        except ValueError:
            raise Exception('Invalid port "{}" in {}: must be an integer in 0..65535.'.format(token, name))
        if port < 0 or port > 65535:
            raise Exception('Out-of-range port {} in {}: must be in 0..65535.'.format(port, name))
        ports.append(str(port))
    if not ports:
        raise Exception('Empty port list for {}: specify at least one port (or 0 for all ports).'.format(name))
    return ', '.join(ports)

def at_update_net_debug_snippet(snippet, args):
    if args.no_tcp:
        snippet = snippet.replace('CONFIG_AT_NET_TCP_DEBUG', '0')
    else:
        tcp_port = at_sanitize_port_list('TCP port list', args.tcp_port)
        snippet = snippet.replace('CONFIG_AT_NET_TCP_DEBUG_PORT_LIST', tcp_port)
        snippet = snippet.replace('CONFIG_AT_NET_TCP_DEBUG', '1')

    if args.no_udp:
        snippet = snippet.replace('CONFIG_AT_NET_UDP_DEBUG', '0')
    else:
        udp_tx_port = at_sanitize_port_list('UDP TX port list', args.udp_tx_port)
        udp_rx_port = at_sanitize_port_list('UDP RX port list', args.udp_rx_port)
        snippet = snippet.replace('CONFIG_AT_NET_UDP_DEBUG_TX_PORT_LIST', udp_tx_port)
        snippet = snippet.replace('CONFIG_AT_NET_UDP_DEBUG_RX_PORT_LIST', udp_rx_port)
        snippet = snippet.replace('CONFIG_AT_NET_UDP_DEBUG', '1')

    if args.no_icmp:
        snippet = snippet.replace('CONFIG_AT_NET_ICMP_DEBUG', '0')
    else:
        snippet = snippet.replace('CONFIG_AT_NET_ICMP_DEBUG', '1')

    # Replace the longer names before any shorter prefix. These two do not
    # share a prefix with CONFIG_AT_NET_DEBUG, but keep them last so the
    # protocol symbols above are already numeric.
    if args.no_ipv4:
        snippet = snippet.replace('CONFIG_AT_NET_IPV4_DEBUG', '0')
    else:
        snippet = snippet.replace('CONFIG_AT_NET_IPV4_DEBUG', '1')

    if args.no_ipv6:
        snippet = snippet.replace('CONFIG_AT_NET_IPV6_DEBUG', '0')
    else:
        snippet = snippet.replace('CONFIG_AT_NET_IPV6_DEBUG', '1')
    return snippet

def at_patch_net_debug_snippet(args):
    wlanif_path = at_findfile(os.getcwd(), wlanif_c_file)
    if not wlanif_path:
        raise Exception('No {} found in {}'.format(wlanif_c_file, os.getcwd()))

    with open(wlanif_path, 'rt') as f:
        cur_data = f.read()

    data = at_read_orig_wlanif(wlanif_path, cur_data)

    # add definition of at_print_pkt_info()
    pos = data.find(at_snippet_pos_pattern)
    if pos < at_snippet_pos_offset:
        raise Exception('No debug snippet entry found.')
    pos -= at_snippet_pos_offset
    debug_snippet = at_update_net_debug_snippet(at_net_debug_snippet, args)
    data = data[:pos] + debug_snippet + data[pos:]

    # add tx caller of at_print_pkt_info()
    pos = data.find(at_net_tx_pos_pattern_idf)
    if pos < 0:
        pos = data.find(at_net_tx_pos_pattern_rtos)
        if pos < 0:
            raise Exception('No TX caller entry found.')
    data = data[:pos] + at_net_tx_caller + '\n    ' + data[pos:]

    # add tx caller of netif tx returns for esp-idf version < v5.4
    pos = data.find(at_net_tx_ret_pos_pattern_v54_before)
    if pos > 0:
        data = data[:pos] + at_net_tx_ret_caller + '\n    ' + data[pos:]

    # add tx caller of netif tx returns for esp-idf version >= v5.4
    pos = data.find(at_net_tx_ret_pos_pattern_v54_after)
    if pos > 0:
        data = data[:pos] + at_net_tx_ret_caller + '\n    ' + data[pos:]

    # add rx caller of at_print_pkt_info()
    pos = data.find(at_net_rx_pos_pattern)
    if pos < 0:
        raise Exception('No RX caller entry found.')
    data = data[:pos] + at_net_rx_caller + '\n    ' + data[pos:]

    if data != cur_data:
        with open(wlanif_path, 'wt') as f:
            f.write(data)
    print('The network debug has been successfully enabled!')

def main():
    parser = argparse.ArgumentParser(description='Enter ESP-IDF directory and run this script. This script helps debugging TCP/UDP/ICMP and above protocol for IPv4 and IPv6. (Attention: this script does not support IP fragment till now.)')
    parser.add_argument('--no-tcp', action='store_true', help='Default: False. It will print the outgoing (TCP TX) and incoming (TCP RX) packets information by default, which includes ip total len, tcp data len, tcp seq, tcp ack, src port, dest port, and tcp flags. TCP flags is the accumulation of CWR:128, ECN:64, Urgent:32, Ack:16, Push:8, Reset:4, SYN:2, FIN:1.')
    parser.add_argument('--tcp-port', type=str, default='0', help='Default: "0". Specify the list of TCP port numbers to monitor. 0 means all ports, and the port numbers should be separated by commas if monitor multiple ports.')
    parser.add_argument('--no-udp', action='store_true', help='Default: False. It will print the outgoing (UDP TX) and incoming (UDP RX) packets information by default, which includes ip total len, src port, dest port, and udp data len.')
    parser.add_argument('--udp-tx-port', type=str, default='0', help='Default: "0". Specify the list of outgoing UDP (UDP TX) port numbers to monitor. 0 means all ports, and the port numbers should be separated by commas if monitor multiple ports.')
    parser.add_argument('--udp-rx-port', type=str, default='53, 67, 68, 123, 546, 547', help='Default: "53, 67, 68, 123, 546, 547". Specify the list of incoming UDP (UDP RX) port numbers to monitor. The port numbers should be separated by commas if monitor multiple ports. You should not set the port number to 0 to prevent UDP RX flooding.')
    parser.add_argument('--no-icmp', action='store_true', help='Default: False. It will print the outgoing (ICMP TX) and incoming (ICMP RX) packets information by default, which includes ip total len, icmp type, id, seq, and icmp data len. IPv6 logs include ICMPv6 Echo Request and Echo Reply only.')
    parser.add_argument('--no-ipv4', action='store_true', help='Default: False. Print IPv4 TCP/UDP/ICMP logs. Log tags are @@tcp-tx, @@tcp-rx, udp-tx, udp-rx, icmp-tx, and icmp-rx.')
    parser.add_argument('--no-ipv6', action='store_true', help='Default: False. Print IPv6 TCP/UDP/ICMPv6 Echo logs. Log tags are @@tcp6-tx, @@tcp6-rx, udp6-tx, udp6-rx, icmp6-tx, and icmp6-rx.')
    parser.add_argument('--sdkconfig', type=argparse.FileType('r'), default=None, help='Mutually exclusive parameter. It should be set alone. The path to the sdkconfig file.')
    parser.add_argument('--restore', action='store_true', help='Mutually exclusive parameter. It should be set alone. It will restore the wlanif.c file to the original state.')
    args = parser.parse_args()

    # check the arguments
    argc = len(sys.argv)
    if args.restore and argc != 2:
        raise Exception('The --restore option should be used alone.')
    if args.sdkconfig and argc != 3:
        raise Exception('The --sdkconfig option should be used alone.')

    if args.restore:
        at_restore_net_debug_if_config()
        sys.exit(0)

    # update the arguments
    if args.sdkconfig:
        at_update_args_if_sdkconfig(args)

    at_patch_net_debug_snippet(args)

if __name__ == '__main__':
    try:
        main()
    except Exception as e:
        ESP_LOGE('{}'.format(e))
        sys.exit(-1)
