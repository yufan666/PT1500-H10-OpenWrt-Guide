# -*- coding: utf-8 -*-
"""ONT Telnet helper — credentials are read from environment variables.

Nothing device-specific (password, MAC, SN) is stored in this file.

Required environment variables:
  ONT_PASS      Telnet login password
  ONT_SU_PASS   password for `su` (root), device-specific

Optional:
  ONT_HOST      default 192.168.1.1
  ONT_USER      default admin

Usage:
  export ONT_PASS='your-telnet-password'
  export ONT_SU_PASS='your-root-password'
  python ont_telnet.py "cat /proc/mtd" "uname -a"
"""
import os
import re
import socket
import sys
import time

HOST = os.environ.get("ONT_HOST", "192.168.1.1")
PORT = 23
IAC, DONT, DO, WONT, WILL = 255, 254, 253, 252, 251
ANSI = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]|\x1b[()][A-Z0-9]|[^\x20-\x7e\r\n]")


class ONT:
    def __init__(self):
        self.s = socket.create_connection((HOST, PORT), timeout=10)
        self.s.settimeout(1)
        self.user = os.environ.get("ONT_USER", "admin")
        self.password = os.environ.get("ONT_PASS", "")
        self.su_password = os.environ.get("ONT_SU_PASS", "")

    def read(self, dur=2.5):
        out = b""
        end = time.time() + dur
        while time.time() < end:
            try:
                d = self.s.recv(65536)
                if d:
                    out += d
                    end = time.time() + 0.6
            except socket.timeout:
                pass
        i, p = 0, b""
        while i < len(out):
            if out[i] == IAC and i + 2 < len(out):
                c, o = out[i + 1], out[i + 2]
                if c == WILL:
                    self.s.sendall(bytes([IAC, DO, o]))
                elif c == DO:
                    self.s.sendall(bytes([IAC, WONT, o]))
                i += 3
            elif out[i] == IAC and i + 1 < len(out):
                i += 2
            else:
                p += out[i:i + 1]
                i += 1
        return ANSI.sub("", p.decode("utf-8", "replace"))

    def send(self, line, wait=2.5, show=True):
        self.s.sendall(line.encode() + b"\r")
        time.sleep(0.3)
        t = self.read(wait)
        if show:
            print(">>> " + line)
            if t.strip():
                print(t.strip())
        return t

    def login(self):
        if not self.password:
            raise RuntimeError("set ONT_PASS first")
        self.read(3)
        self.send(self.user, 2, show=False)
        self.send(self.password, 3, show=False)
        if self.su_password:
            self.send("su", 2, show=False)
            self.send(self.su_password, 3, show=False)
        else:
            print("[!] ONT_SU_PASS not set: staying in the limited shell")

    def close(self):
        try:
            self.s.close()
        except Exception:
            pass


if __name__ == "__main__":
    ont = ONT()
    ont.login()
    for cmd in sys.argv[1:]:
        ont.send(cmd, 3)
    ont.close()
