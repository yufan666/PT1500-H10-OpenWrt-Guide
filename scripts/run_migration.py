# -*- coding: utf-8 -*-
"""Run rtl9617c-migration-tools on the ONT and keep the Telnet session alive.

Before running, export credentials (see scripts/ont_telnet.py):
  export ONT_PASS='...' ONT_SU_PASS='...'

The tool serves http://192.168.1.1:3333/ during the migration phase.
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ont_telnet import ONT

ont = ONT()
ont.login()
ont.send("cd /tmp && ./rtl9617c-migration-tools", 3)

deadline = time.time() + 3600
while time.time() < deadline:
    try:
        t = ont.read(5)
        if t.strip():
            print(t.strip(), flush=True)
    except Exception as e:
        print("recv ended:", e, flush=True)
        break
