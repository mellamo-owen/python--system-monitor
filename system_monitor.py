#!/usr/bin/env python3
"""
SYSTEM MONITOR - DevOps Tool
Monitors CPU, RAM, Disk, and Network usage
Compatible with Linux, Termux, and Unix systems
"""

import os
import time
import json
import platform
from datetime import datetime
from pathlib import Path

# ============================================
# CPU FUNCTIONS
# ============================================

def get_cpu_count():
    """Get number of CPU cores"""
    return os.cpu_count()

def get_cpu_usage():
    """Get CPU usage percentage"""
    try:
        # Read /proc/stat for Linux/Termux
        with open('/proc/stat', 'r') as f:
            line = f.readline().strip()
        
        parts = line.split()
        user = int(parts[1])
        nice = int(parts[2])
        system = int(parts[3])
        idle = int(parts[4])
        
        total = user + nice + system + idle
        return total, idle
    except:
        # Fallback for non-Linux systems
        return 0, 0

def calculate_cpu_percent(prev_total, prev_idle, curr_total, curr_idle):
    """Calculate CPU usage percentage between two measurements"""
    total_delta = curr_total - prev_total
    idle_delta = curr_idle - prev_idle
    
    if total_delta == 0:
        return 0.0
    
    busy = total_delta - idle_delta
    return round((busy / total_delta) * 100, 1)

# ============================================
# MEMORY FUNCTIONS
# ============================================

def get_memory_info():
    """Get memory usage information"""
    try:
        with open('/proc/meminfo', 'r') as f:
            mem_info = {}
            for line in f:
                if line.startswith('MemTotal:'):
                    mem_info['total'] = int(line.split()[1])
                elif line.startswith('MemAvailable:'):
                    mem_info['available'] = int(line.split()[1])
            
            mem_info['used'] = mem_info['total'] - mem_info['available']
            mem_info['percent'] = round((mem_info['used'] / mem_info['total']) * 100, 1)
            mem_info['total_mb'] = round(mem_info['total'] / 1024, 1)
            mem_info['used_mb'] = round(mem_info['used'] / 1024, 1)
            mem_info['available_mb'] = round(mem_info['available'] / 1024, 1)
            
            return mem_info
    except:
        return {'total_mb': 0, 'used_mb': 0, 'available_mb': 0, 'percent': 0}

# ============================================
# DISK FUNCTIONS
# ============================================

def get_disk_info():
    """Get disk usage information"""
    try:
        statvfs = os.statvfs('/')
        block_size = statvfs.f_frsize
        total_blocks = statvfs.f_blocks
        free_blocks = statvfs.f_bfree
        
        total_bytes = total_blocks * block_size
        free_bytes = free_blocks * block_size
        used_bytes = total_bytes - free_bytes
        
        total_gb = round(total_bytes / (1024**3), 2)
        used_gb = round(used_bytes / (1024**3), 2)
        free_gb = round(free_bytes / (1024**3), 2)
        percent = round((used_bytes / total_bytes) * 100, 1)
        
        return {'total_gb': total_gb, 'used_gb': used_gb, 'free_gb': free_gb, 'percent': percent}
    except:
        return {'total_gb': 0, 'used_gb': 0, 'free_gb': 0, 'percent': 0}

# ============================================
# NETWORK FUNCTIONS
# ============================================

def get_network_stats():
    """Get network interface statistics"""
    interfaces = []
    try:
        with open('/proc/net/dev', 'r') as f:
            lines = f.readlines()[2:]
            for line in lines:
                parts = line.strip().split()
                if len(parts) >= 9:
                    interface = parts[0].rstrip(':')
                    if interface != 'lo':
                        rx_bytes = int(parts[1])
                        tx_bytes = int(parts[9])
                        rx_mb = round(rx_bytes / (1024**2), 2)
                        tx_mb = round(tx_bytes / (1024**2), 2)
                        interfaces.append({'name': interface, 'rx_mb': rx_mb, 'tx_mb': tx_mb})
    except:
        pass
    return interfaces

# ============================================
# LOGGING FUNCTIONS
# ============================================

def save_log(data):
    """Save monitoring data to JSON file"""
    log_dir = Path.home() / 'system_monitor_logs'
    log_dir.mkdir(exist_ok=True)
    
    filename = f"monitor_{datetime.now().strftime('%Y%m%d')}.json"
    filepath = log_dir / filename
    
    existing = []
    if filepath.exists():
        with open(filepath, 'r') as f:
            existing = json.load(f)
    
    existing.append(data)
    
    if len(existing) > 1000:
        existing = existing[-1000:]
    
    with open(filepath, 'w') as f:
        json.dump(existing, f, indent=2)
    
    return str(filepath)

# ============================================
# DISPLAY FUNCTIONS
# ============================================

def print_header(title):
    """Print formatted header"""
    print("\n" + "═" * 50)
    print(f"  {title}")
    print("═" * 50)

def draw_bar(percent, width=30):
    """Draw a progress bar"""
    filled = int(width * percent / 100)
    bar = "█" * filled + "░" * (width - filled)
    return f"[{bar}] {percent}%"

# ============================================
# MAIN MONITORING LOOP
# ============================================

def main():
    print("\n" + "█" * 50)
    print("   📊 PYTHON SYSTEM MONITOR - DevOps Tool")
    print("█" * 50)
    print(f"🖥️  Hostname: {platform.node()}")
    print(f"🐍 Python: {platform.python_version()}")
    print(f"📂 Logs: ~/system_monitor_logs/")
    print("\nPress Ctrl+C to stop\n")
    
    # Get initial CPU readings
    prev_total, prev_idle = get_cpu_usage()
    time.sleep(1)
    
    try:
        while True:
            os.system('clear')
            
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n📅 {timestamp}")
            
            # CPU Section
            print_header("CPU INFORMATION")
            curr_total, curr_idle = get_cpu_usage()
            cpu_percent = calculate_cpu_percent(prev_total, prev_idle, curr_total, curr_idle)
            prev_total, prev_idle = curr_total, curr_idle
            
            print(f"CPU Cores: {get_cpu_count()}")
            print(f"CPU Usage: {cpu_percent}%")
            print(draw_bar(cpu_percent))
            
            # Memory Section
            print_header("MEMORY INFORMATION")
            mem = get_memory_info()
            print(f"Total: {mem['total_mb']} MB")
            print(f"Used: {mem['used_mb']} MB ({mem['percent']}%)")
            print(f"Available: {mem['available_mb']} MB")
            print(draw_bar(mem['percent']))
            
            # Disk Section
            print_header("DISK INFORMATION")
            disk = get_disk_info()
            print(f"Total: {disk['total_gb']} GB")
            print(f"Used: {disk['used_gb']} GB ({disk['percent']}%)")
            print(f"Free: {disk['free_gb']} GB")
            print(draw_bar(disk['percent']))
            
            # Network Section
            print_header("NETWORK STATISTICS")
            networks = get_network_stats()
            if networks:
                for net in networks:
                    print(f"{net['name']}: ↓{net['rx_mb']} MB ↑{net['tx_mb']} MB")
            else:
                print("No network interfaces found")
            
            # Save to log
            log_data = {
                'timestamp': timestamp,
                'cpu': {'percent': cpu_percent, 'cores': get_cpu_count()},
                'memory': {'total_mb': mem['total_mb'], 'used_mb': mem['used_mb'], 'percent': mem['percent']},
                'disk': {'total_gb': disk['total_gb'], 'used_gb': disk['used_gb'], 'percent': disk['percent']}
            }
            log_path = save_log(log_data)
            
            print_header("STATUS")
            print(f"💾 Logging to: {log_path}")
            print("⏹️  Press Ctrl+C to stop")
            
            time.sleep(5)
            
    except KeyboardInterrupt:
        print("\n\n✅ Monitoring stopped. Logs saved in ~/system_monitor_logs/")

if __name__ == "__main__":
    main()
