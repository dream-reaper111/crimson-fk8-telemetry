#!/usr/bin/env python3
"""Create a local self-signed certificate for an explicitly selected private IP."""
import argparse
import ipaddress
import os
import subprocess
from pathlib import Path


def provision(directory, address, days=30):
    ip = ipaddress.ip_address(address)
    if not (ip.is_private or ip.is_loopback):
        raise ValueError("Certificate address must be private or loopback")
    if not 1 <= days <= 365:
        raise ValueError("Certificate lifetime out of range")
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    cert, key = directory / "dashboard.crt", directory / "dashboard.key"
    if cert.exists() or key.exists():
        raise FileExistsError("Certificate or key already exists; rotate explicitly")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:3072", "-nodes",
                    "-keyout", str(key), "-out", str(cert), "-days", str(days),
                    "-subj", "/CN=Crimson FK8 local dashboard",
                    "-addext", f"subjectAltName=IP:{ip}"], check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=30)
    os.chmod(key, 0o600)
    os.chmod(cert, 0o600)
    return cert, key


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("private_ip")
    parser.add_argument("--days", type=int, default=30)
    args = parser.parse_args()
    cert, key = provision(args.directory, args.private_ip, args.days)
    print(f"Certificate: {cert}\nPrivate key: {key}\nTrust the certificate explicitly on the owner's tablet before using HTTPS/WSS.")


if __name__ == "__main__":
    main()
