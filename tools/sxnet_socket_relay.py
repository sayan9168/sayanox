#!/usr/bin/env python3
"""Bounded AF_INET TCP/UDP helper for the public stdlib/net.sa socket API.

The Sayanox API supervises this one-shot process through spawn/child pipes. This
helper owns real kernel sockets; it is not the fixed HTTP fixture transport in
sxnet_io_lib.sa. The wire protocol is length-framed so payloads may contain
newlines and NUL bytes. It intentionally has no DNS, IPv6, TLS, multi-client,
nonblocking, or binary-address metadata contract beyond IPv4 UDP recvfrom.
"""

from __future__ import annotations

import ipaddress
import os
import select
import socket
import sys

MAX_PAYLOAD = 4096
MAX_LINE = 128


class ProtocolError(ValueError):
    pass


def write_all(fd: int, data: bytes) -> None:
    view = memoryview(data)
    while view:
        written = os.write(fd, view)
        if written <= 0:
            raise OSError("short relay write")
        view = view[written:]


def write_line(text: str) -> None:
    write_all(1, text.encode("ascii") + b"\n")


def read_line(fd: int = 0) -> bytes | None:
    """Read one bounded line without consuming a following binary payload."""
    line = bytearray()
    while len(line) <= MAX_LINE:
        byte = os.read(fd, 1)
        if not byte:
            if line:
                raise ProtocolError("truncated line")
            return None
        if byte == b"\n":
            return bytes(line)
        line.extend(byte)
    raise ProtocolError("line exceeds bound")


def read_exact(fd: int, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining:
        chunk = os.read(fd, remaining)
        if not chunk:
            raise ProtocolError("truncated payload")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def parse_uint(text: str, maximum: int) -> int:
    if not text or not text.isascii() or not text.isdecimal():
        raise ProtocolError("invalid decimal integer")
    value = int(text, 10)
    if value > maximum:
        raise ProtocolError("decimal integer exceeds bound")
    return value


def parse_ipv4(text: str) -> str:
    try:
        return str(ipaddress.IPv4Address(text))
    except ipaddress.AddressValueError as error:
        raise ProtocolError("invalid IPv4 address") from error


def read_payload(size_text: str) -> bytes:
    size = parse_uint(size_text, MAX_PAYLOAD)
    return read_exact(0, size)


def reply_data(payload: bytes) -> None:
    if len(payload) > MAX_PAYLOAD:
        write_line("ERR")
        return
    write_line(f"DATA {len(payload)}")
    if payload:
        write_all(1, payload)


def reply_from(payload: bytes, peer: tuple[str, int]) -> None:
    if len(payload) > MAX_PAYLOAD:
        write_line("ERR")
        return
    write_line(f"FROM {len(payload)} {peer[0]} {peer[1]}")
    if payload:
        write_all(1, payload)


def socket_for(mode: str, host: str, port: int) -> tuple[socket.socket, int]:
    if mode in {"tcp-connect", "tcp-listen"}:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    else:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    try:
        if mode == "tcp-connect":
            if port == 0:
                raise ProtocolError("connect port must be nonzero")
            sock.settimeout(5.0)
            sock.connect((host, port))
            sock.settimeout(None)
        elif mode == "tcp-listen":
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((host, port))
            sock.listen(1)
        elif mode == "udp-connect":
            if port == 0:
                raise ProtocolError("connect port must be nonzero")
            sock.connect((host, port))
        elif mode == "udp-bind":
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind((host, port))
        else:
            raise ProtocolError("unsupported socket mode")
        return sock, int(sock.getsockname()[1])
    except BaseException:
        sock.close()
        raise


def accept_one(listener: socket.socket) -> socket.socket | None:
    """Wait for one peer, but let child_close cancel a not-yet-used listener."""
    while True:
        ready, _, _ = select.select([listener, 0], [], [])
        if 0 in ready:
            pending = os.read(0, 1)
            if not pending:
                return None
            raise ProtocolError("unexpected command before accept")
        connection, _peer = listener.accept()
        return connection


def serve(sock: socket.socket, mode: str) -> int:
    connected_udp = mode == "udp-connect"
    bound_udp = mode == "udp-bind"
    tcp = mode.startswith("tcp-")

    while True:
        raw = read_line()
        if raw is None:
            return 0
        operation = ""
        try:
            command = raw.decode("ascii")
            fields = command.split(" ")
            operation = fields[0]

            if operation == "S" and len(fields) == 2:
                if not (tcp or connected_udp):
                    raise ProtocolError("send requires a connected socket")
                payload = read_payload(fields[1])
                if tcp:
                    sock.sendall(payload)
                    count = len(payload)
                else:
                    count = sock.send(payload)
                write_line(f"OK {count}")
                continue

            if operation == "T" and len(fields) == 4:
                if not (connected_udp or bound_udp):
                    raise ProtocolError("sendto requires a UDP socket")
                address = parse_ipv4(fields[1])
                destination_port = parse_uint(fields[2], 65535)
                if destination_port == 0:
                    raise ProtocolError("sendto port must be nonzero")
                payload = read_payload(fields[3])
                count = sock.sendto(payload, (address, destination_port))
                write_line(f"OK {count}")
                continue

            if operation == "R" and len(fields) == 2:
                if not (tcp or connected_udp or bound_udp):
                    raise ProtocolError("receive requires a socket")
                size = parse_uint(fields[1], MAX_PAYLOAD)
                if size == 0:
                    raise ProtocolError("receive size must be nonzero")
                if bound_udp:
                    payload, _peer = sock.recvfrom(size)
                else:
                    payload = sock.recv(size)
                if tcp and not payload:
                    write_line("EOF")
                    return 0
                reply_data(payload)
                continue

            if operation == "F" and len(fields) == 2:
                if not (connected_udp or bound_udp):
                    raise ProtocolError("recvfrom requires a UDP socket")
                size = parse_uint(fields[1], MAX_PAYLOAD)
                if size == 0:
                    raise ProtocolError("receive size must be nonzero")
                payload, peer = sock.recvfrom(size)
                reply_from(payload, peer)
                continue

            raise ProtocolError("unknown or malformed socket command")
        except (UnicodeDecodeError, OSError, ProtocolError, ValueError, OverflowError):
            write_line("ERR")
            # A malformed request must not desynchronize a later binary frame.
            # Socket-level errors are recoverable at this API boundary; the
            # next call can still close the child cleanly or retry explicitly.
            if isinstance(raw, bytes) and operation in {"S", "T"}:
                # The length may have been parsed before a failure. Do not try
                # to consume unknown bytes; fail the session closed instead.
                return 1


def main() -> int:
    sock: socket.socket | None = None
    try:
        raw = read_line()
        if raw is None:
            return 2
        fields = raw.decode("ascii").split(" ")
        if len(fields) != 3:
            raise ProtocolError("startup requires mode, IPv4 address and port")
        mode, host_text, port_text = fields
        if mode not in {"tcp-connect", "tcp-listen", "udp-connect", "udp-bind"}:
            raise ProtocolError("unsupported socket mode")
        host = parse_ipv4(host_text)
        port = parse_uint(port_text, 65535)
        sock, actual_port = socket_for(mode, host, port)
        write_line(f"READY {actual_port}")

        if mode == "tcp-listen":
            connection = accept_one(sock)
            sock.close()
            sock = None
            if connection is None:
                return 0
            write_line("ACCEPT")
            sock = connection

        return serve(sock, mode)
    except (OSError, ProtocolError, UnicodeDecodeError, ValueError, OverflowError):
        try:
            write_line("ERR")
        except OSError:
            pass
        return 1
    finally:
        if sock is not None:
            sock.close()


if __name__ == "__main__":
    raise SystemExit(main())
