# Lab-10---Server-Hardening
Linux server security audits using Lynis and Python health monitoring on Ubuntu and CentOS.
# Lab 10 - Server Hardening

## Overview

In this lab, I performed security audits on Ubuntu and CentOS using Lynis. I reviewed the findings and made security improvements to both servers. I also corrected a poorly written Python script to monitor server health.

## Script Features

- CPU usage monitoring
- Memory usage monitoring
- Disk usage monitoring
- Network connectivity testing
- Adjustable warning thresholds
- Automatic health report generation

## How to Run

`python3 ServerHealthCheck.py`

The report is saved in `~/reports/server_health.log`.

## Testing

The script was successfully tested on Ubuntu and CentOS. Flake8 returned no errors on either server. I also verified that running the script again replaces the previous report instead of duplicating the results.

## Lynis Results

- Ubuntu: 67/100
- CentOS: 68/100

## Sources

- https://cisofy.com/lynis/
- https://docs.python.org/3/
- https://flake8.pycqa.org/
