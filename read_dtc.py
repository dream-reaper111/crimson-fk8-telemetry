#!/usr/bin/env python3
"""Opt-in, stationary standard OBD-II Mode 03 read; never clears codes or writes ECU."""
import argparse, json, re, time
from pathlib import Path

def read_codes(connection, commands):
    speed, dtc = commands.SPEED, commands.GET_DTC
    def raw(cmd):
        value=cmd.command
        return value.encode("ascii") if isinstance(value,str) else value
    if raw(speed)!=b"010D" or raw(dtc)!=b"03" or not connection.supports(speed) or not connection.supports(dtc):
        raise RuntimeError("Required standard commands not supported")
    r=connection.query(speed,force=False)
    if r.is_null() or float(r.value.to("mph").magnitude)!=0:
        raise RuntimeError("Parked speed of zero not confirmed; refusing")
    r=connection.query(dtc,force=False)
    if r.is_null() or not isinstance(r.value,list):
        raise RuntimeError("No valid diagnostic response")
    codes=[]
    for code,description in r.value[:100]:
        if isinstance(code,str) and re.fullmatch(r"[PCBU][0-9A-F]{4}",code):
            codes.append({"code":code,"description":str(description or "")[:250]})
    return codes

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--obd-port",required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--parked-confirm",action="store_true",help="Confirm parked, secured vehicle and no concurrent adapter session")
    a=p.parse_args()
    if not a.parked_confirm: p.error("park and secure vehicle; stop other OBD applications first")
    if a.output.exists(): p.error("output already exists")
    import obd
    c=obd.OBD(portstr=a.obd_port,fast=False,timeout=1)
    try:
        if not c.is_connected(): raise RuntimeError("No ECU connection")
        codes=read_codes(c,obd.commands)
        with a.output.open("x",encoding="utf-8") as f:
            json.dump({"schema":"fk8-dtc-v1","source":"OBD_MODE03","capturedAt":time.time(),"codes":codes},f,indent=2)
        print(f"Read {len(codes)} reported codes. No codes cleared.")
    finally: c.close()
if __name__=="__main__": main()
