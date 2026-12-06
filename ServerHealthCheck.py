#!/usr/bin/env python3
# Python standard library: https://docs.python.org/3/library/
import datetime
import os
from pathlib import Path
import socket
import subprocess
import time

# Adjustable percentage thresholds for health alerts.
CPU_LIMIT = 90
MEMORY_LIMIT = 85
DISK_LIMIT = 80
# pathlib: https://docs.python.org/3/library/pathlib.html
REPORT = Path.home() / 'reports' / 'server_health.log'


# subprocess: https://docs.python.org/3/library/subprocess.html
# Run commands without a shell and check their exit status.
def run_command(args):
    return subprocess.run(args, capture_output=True, text=True,
                          env=dict(os.environ, LC_ALL='C'), timeout=10)


# proc statistics: https://man7.org/linux/man-pages/man5/proc_stat.5.html
# Read CPU counters, excluding guest time already counted in user time.
def cpu_sample():
    values = list(map(int, Path('/proc/stat').read_text().splitlines()[0]
                      .split()[1:9]))
    return sum(values), values[3] + values[4]


# Compare two CPU samples; the interval measures actual CPU activity.
# https://docs.python.org/3/library/time.html#time.sleep
def check_cpu():
    total1, idle1 = cpu_sample()
    time.sleep(1)
    total2, idle2 = cpu_sample()
    usage = 100 * (1 - (idle2 - idle1) / (total2 - total1))
    return metric('CPU', usage, CPU_LIMIT)


# https://man7.org/linux/man-pages/man5/proc_meminfo.5.html
# Available memory accounts for reclaimable memory and cache.
def check_memory():
    data = {}
    for line in Path('/proc/meminfo').read_text().splitlines():
        key, value = line.split(':', 1)
        data[key] = int(value.split()[0])
    usage = 100 * (1 - data['MemAvailable'] / data['MemTotal'])
    return metric('Memory', usage, MEMORY_LIMIT)


# https://www.gnu.org/software/coreutils/manual/html_node/df-invocation.html
# Report usage for local persistent filesystems.
def check_disk():
    result = run_command(['df', '-Pl', '-x', 'tmpfs', '-x', 'devtmpfs'])
    result.check_returncode()
    lines = []
    for line in result.stdout.splitlines()[1:]:
        fields = line.split(maxsplit=5)
        usage = int(fields[4].rstrip('%'))
        lines.append(metric('Disk ' + fields[5], usage, DISK_LIMIT))
    return '\n'.join(lines)


# https://man7.org/linux/man-pages/man8/ping.8.html
# https://man7.org/linux/man-pages/man8/ip.8.html
# Check two independent public targets and display local IP information.
def check_network():
    lines = []
    reachable = False
    for host in ('1.1.1.1', '8.8.8.8'):
        result = run_command(['ping', '-c', '1', '-W', '2', host])
        success = result.returncode == 0
        reachable = reachable or success
        status = 'reachable' if success else 'no reply'
        lines.append(f'{host}: {status}')
    status = 'reachable' if reachable else 'not confirmed (ICMP blocked?)'
    lines.append(f'External connectivity: {status}')
    result = run_command(['ip', '-brief', 'address'])
    result.check_returncode()
    lines.append(result.stdout.strip())
    return '\n'.join(lines)


# Python formatting: https://docs.python.org/3/tutorial/inputoutput.html
# Apply the configured threshold consistently to each resource.
def metric(name, usage, limit):
    status = 'ALERT' if usage >= limit else 'OK'
    return f'{name}: {usage:.2f}% (limit {limit}%) - {status}'


# https://docs.python.org/3/library/datetime.html
# https://docs.python.org/3/library/socket.html#socket.gethostname
# https://docs.python.org/3/library/pathlib.html
# Collect each check once and overwrite the previous report.
def main():
    lines = ['SERVER HEALTH REPORT',
             f'Generated: {datetime.datetime.now().astimezone().isoformat()}',
             f'Host: {socket.gethostname()}']
    for name, check in [('CPU', check_cpu), ('Memory', check_memory),
                        ('Disk', check_disk), ('Network', check_network)]:
        try:
            lines.append(check())
        except (OSError, ValueError, KeyError, IndexError,
                ZeroDivisionError, subprocess.SubprocessError) as error:
            lines.append(f'{name}: unavailable ({error})')
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text('\n\n'.join(lines) + '\n', encoding='utf-8')
    print(f'Health check complete. Report saved to {REPORT}')


# https://docs.python.org/3/library/__main__.html
if __name__ == '__main__':
    main()
