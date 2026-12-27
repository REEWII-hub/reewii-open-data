# -*- coding: utf-8 -*-
"""Shared connector: use the local proxy when it is running, otherwise go direct.

The proxy (127.0.0.1:7890, US exit) is only needed for off-site accounts. Shopify Admin API
writes work either way, so the scripts stay runnable when the proxy client is closed.
"""
import http.client
import socket


def connect(host, ctx, timeout=180):
    try:
        s = socket.create_connection(("127.0.0.1", 7890), timeout=3)
        s.close()
        c = http.client.HTTPSConnection("127.0.0.1", 7890, context=ctx, timeout=timeout)
        c.set_tunnel(host, 443)
        print("[conn] via proxy 127.0.0.1:7890 ->", host)
        return c
    except OSError:
        print("[conn] proxy down, direct ->", host)
        return http.client.HTTPSConnection(host, 443, context=ctx, timeout=timeout)
