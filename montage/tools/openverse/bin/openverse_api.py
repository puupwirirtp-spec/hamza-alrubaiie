#!/usr/bin/env python3
"""Official Openverse API fallback (keyless, rate-limited)."""
import argparse, json, subprocess, urllib.parse, sys
p=argparse.ArgumentParser(); p.add_argument("query"); p.add_argument("--page-size",type=int,default=5); p.add_argument("--license-type",default="commercial")
a=p.parse_args()
url="https://api.openverse.org/v1/images/?"+urllib.parse.urlencode({"q":a.query,"page_size":a.page_size,"license_type":a.license_type})
r=subprocess.run(["curl","-sS","--max-time","45",url],capture_output=True,text=True)
print(r.stdout); sys.exit(r.returncode)
