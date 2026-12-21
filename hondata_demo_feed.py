#!/usr/bin/env python3
"""Generate TEST-only normalized mixture snapshots, never real ECU readings."""
import argparse,json,math,os,tempfile,time
from pathlib import Path

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--path",type=Path,required=True)
    a=p.parse_args()
    if not a.path.parent.is_dir(): p.error("parent must exist")
    if a.path.exists(): p.error("choose a new path; will not replace another feed at startup")
    start=time.monotonic()
    print("TEST only; Ctrl+C stops updates. Snapshot expires in three seconds.",flush=True)
    try:
        while True:
            t=time.monotonic()-start
            data={"schema":1,"profile":"hondata","source":"TEST","timestamp":time.time(),
                  "fields":{"afr":round(13.7+math.sin(t/4),3),"lambda":round(.95+.05*math.sin(t/4),3),"knock":int(t//20)%4}}
            with tempfile.NamedTemporaryFile(mode="w",dir=a.path.parent,delete=False) as f:
                json.dump(data,f)
                tmp=f.name
            os.replace(tmp,a.path)
            time.sleep(.5)
    except KeyboardInterrupt:
        pass
if __name__=="__main__":main()
