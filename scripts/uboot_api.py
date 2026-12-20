#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Driver for RTL9617C U-Boot Web API (192.168.0.1).
Usage:
  python uboot_api.py status
  python uboot_api.py envdefault
  python uboot_api.py env
  python uboot_api.py ubirebuild
  python uboot_api.py upload <op> <target> <file>     # op: firmware/uboot/factory/nand/ram
  python uboot_api.py job <op> [k=v ...]
  python uboot_api.py reboot
"""
import json, sys, time, urllib.request, urllib.error

BASE = "http://192.168.0.1"

def api(method, path, body=None, raw=None, timeout=30):
    url = BASE + path
    data = None
    headers = {"Accept": "application/json"}
    if raw is not None:
        data = raw
        headers["Content-Type"] = "application/octet-stream"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = r.read()
            if not d:
                return {}
            try:
                return json.loads(d)
            except Exception:
                return {"_text": d[:400].decode("utf-8", "replace")}
    except urllib.error.HTTPError as e:
        d = e.read()
        try:
            return json.loads(d)
        except Exception:
            raise RuntimeError("HTTP %s: %s" % (e.code, d[:300]))

def status():
    return api("GET", "/api/status")

def wait_job(jid, timeout=600, quiet=False):
    t0 = time.time()
    last = ""
    while time.time() - t0 < timeout:
        s = status()
        j = s.get("job", {})
        cur = "%s %s %s/%s" % (j.get("op"), j.get("state"), j.get("done"), j.get("total"))
        if cur != last and not quiet:
            print("   job:", j.get("op"), j.get("state"), "code=%s" % j.get("code"),
                  "err=%r" % j.get("error"), "phase=%s" % j.get("phase"), flush=True)
            last = cur
        if j.get("id") == jid and j.get("state") == "done":
            if j.get("code"):
                raise RuntimeError("job failed: code=%s error=%s" % (j.get("code"), j.get("error")))
            return s
        if j.get("id", 0) > jid:
            raise RuntimeError("job id moved on: %s" % cur)
        time.sleep(0.5)
    raise TimeoutError("job timeout")

def run_job(op, args=None, timeout=600):
    body = {"op": op}
    if args:
        body.update(args)
    r = api("POST", "/api/job", body)
    print("POST /api/job %s -> %s" % (body, json.dumps(r, ensure_ascii=False)[:300]), flush=True)
    j = r.get("job")
    if j:
        return wait_job(j if isinstance(j, int) else j.get("id"), timeout)
    return status()

def upload(op, target, path, timeout=900):
    import os
    size = os.path.getsize(path)
    print("upload %s target=%r size=%d" % (op, target, size), flush=True)
    o = api("POST", "/api/write", {"op": op, "target": target, "size": size})
    print("  open:", json.dumps(o, ensure_ascii=False)[:300], flush=True)
    wid = o["id"]
    if o.get("job"):
        wait_job(o["job"] if isinstance(o["job"], int) else o["job"].get("id"), timeout)
    chunk = o["chunk"]
    sent = 0
    t0 = time.time()
    with open(path, "rb") as f:
        while sent < size:
            part = f.read(min(chunk, size - sent))
            for attempt in range(4):
                try:
                    r = api("POST", "/api/write/%s?offset=%d" % (wid, sent), raw=part, timeout=120)
                    break
                except Exception as e:
                    print("  chunk @%d err: %s (retry)" % (sent, e), flush=True)
                    time.sleep(1.5)
                    if attempt == 3:
                        raise
            sent += len(part)
            print("  sent %d/%d (%.1f%%) %.0fs" % (sent, size, 100.0 * sent / size, time.time() - t0), flush=True)
            if isinstance(r, dict) and r.get("job"):
                wait_job(r["job"] if isinstance(r["job"], int) else r["job"].get("id"), timeout, quiet=True)
    print("  committing (write-commit)...", flush=True)
    c = api("POST", "/api/job", {"op": "write-commit", "id": wid})
    print("  commit resp:", json.dumps(c, ensure_ascii=False)[:300], flush=True)
    if c.get("job"):
        wait_job(c["job"] if isinstance(c["job"], int) else c["job"].get("id"), timeout)
    print("  upload done OK", flush=True)

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "status":
        print(json.dumps(status(), ensure_ascii=False, indent=2))
    elif cmd == "env":
        print(json.dumps(api("GET", "/api/env"), ensure_ascii=False, indent=2))
    elif cmd == "info":
        print(json.dumps(api("GET", "/api/info"), ensure_ascii=False, indent=2))
    elif cmd == "envdefault":
        run_job("env-default")
    elif cmd == "ubirebuild":
        run_job("ubi-rebuild", timeout=300)
    elif cmd == "reboot":
        try:
            run_job("reboot", timeout=5)
        except Exception as e:
            print("reboot call ended:", e)
        print("reboot requested")
    elif cmd == "job":
        args = {}
        for kv in sys.argv[3:]:
            k, v = kv.split("=", 1)
            args[k] = v
        run_job(sys.argv[2], args)
    elif cmd == "upload":
        upload(sys.argv[2], sys.argv[3] if sys.argv[3] != "-" else "", sys.argv[4])
    else:
        print(__doc__)

if __name__ == "__main__":
    main()
