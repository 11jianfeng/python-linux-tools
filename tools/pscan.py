#!/usr/bin/env python3
"""
pscan.py - 端口扫描 Python 版 nmap 精简替代

用法:
    ./pscan.py -t 192.168.1.1
    ./pscan.py -t scanme.nmap.org -p 22,80,443
    ./pscan.py -t 10.0.0.5 -p 1-1000 --threads 200 --timeout 0.8
    ./pscan.py -t 192.168.1.1 -p 1-65535 --threads 500 -o json

依赖: 仅标准库
出了事情不跟我有关系
"""

import argparse
import json
import socket
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime

# 常见服务端口映射
SERVICES = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
    3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 6379: "Redis",
    8080: "HTTP-Alt", 8443: "HTTPS-Alt", 27017: "MongoDB",
}


def parse_ports(spec: str) -> list[int]:
    """解析 '22,80,443' 或 '1-1000' 或 'all'"""
    if spec.lower() == "all":
        return list(range(1, 65536))
    ports = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            ports.update(range(int(a), int(b) + 1))
        else:
            ports.add(int(part))
    return sorted(ports)


def scan_port(host: str, port: int, timeout: float) -> tuple[int, str, str | None]:
    """
    返回 (port, state, banner_or_None)
    state: 'open' | 'closed' | 'filtered'
    """
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        result = s.connect_ex((host, port))
        if result != 0:
            # ECONNREFUSED 通常表示 closed；超时/其他错误算 filtered
            return port, "closed", None

        # 尝试 banner grabbing（轻量探测）
        banner = None
        try:
            s.settimeout(min(timeout, 0.5))
            data = s.recv(256)
            if data:
                banner = data.decode("utf-8", errors="replace").strip()[:100]
        except (socket.timeout, OSError):
            pass

        return port, "open", banner
    except socket.timeout:
        return port, "filtered", None
    except OSError:
        return port, "filtered", None
    finally:
        s.close()


def resolve(host: str) -> str:
    """解析主机名，返回 IP；失败则抛异常"""
    try:
        return socket.gethostbyname(host)
    except socket.gaierror as e:
        print(f"无法解析主机 {host}: {e}", file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="TCP 端口扫描（纯标准库，nmap 精简替代）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("-t", "--target", required=True, help="目标 IP 或域名")
    parser.add_argument("-p", "--ports", default="1-1024",
                        help="端口范围：80、22,80,443、1-1000、all（默认 1-1024）")
    parser.add_argument("--threads", type=int, default=100, help="并发线程数（默认 100）")
    parser.add_argument("--timeout", type=float, default=1.0, help="单端口超时秒数（默认 1.0）")
    parser.add_argument("--no-banner", action="store_true", help="跳过 banner 抓取，更快")
    parser.add_argument("-o", "--output", choices=["json", "txt"], help="输出格式")
    parser.add_argument("-v", "--verbose", action="store_true", help="显示 closed 端口")
    args = parser.parse_args()

    ip = resolve(args.target)
    ports = parse_ports(args.ports)

    print(f"目标: {args.target} ({ip})")
    print(f"端口: {len(ports)} 个 | 线程: {args.threads} | 超时: {args.timeout}s\n")

    start = time.time()
    results = []
    open_ports = []

    with ThreadPoolExecutor(max_workers=args.threads) as ex:
        futures = {ex.submit(scan_port, ip, p, args.timeout): p for p in ports}
        for fut in as_completed(futures):
            port, state, banner = fut.result()
            results.append((port, state, banner))
            if state == "open":
                svc = SERVICES.get(port, "unknown")
                line = f"[OPEN] {port:>5}  {svc:<12}"
                if banner and not args.no_banner:
                    line += f"  {banner}"
                print(line)
                open_ports.append((port, svc, banner))
            elif state == "filtered" and args.verbose:
                print(f"[FILTERED] {port:>5}")

    elapsed = time.time() - start
    print(f"\n{'─' * 50}")
    print(f"扫描完成: {len(open_ports)} 个开放端口 | 耗时 {elapsed:.2f}s")

    if args.output == "json":
        report = {
            "scan_info": {
                "target": args.target,
                "ip": ip,
                "timestamp": datetime.now().isoformat(timespec="seconds"),
                "elapsed_s": round(elapsed, 2),
                "open_count": len(open_ports),
            },
            "results": [
                {"port": p, "state": "open", "service": svc, "banner": b}
                for p, svc, b in sorted(open_ports)
            ],
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
    elif args.output == "txt":
        for p, svc, b in sorted(open_ports):
            print(f"{p}\t{svc}\t{b or ''}")


if __name__ == "__main__":
    main()