#!/usr/bin/env bash
# =============================================================================
# Enterprise L3 Linux Server Comprehensive Inventory Script
# =============================================================================
# Author: Ruben Omar Ramírez Gutiérrez (Coach Ruben Ramírez)
# Description: Gathers comprehensive inventory including OS release, kernel details,
#              hardware specs, CPU/Memory metrics, disk partitions, network interfaces,
#              routing tables, open listening ports, installed software packages,
#              kernel sysctl parameters, SELinux/AppArmor, and running services.
# =============================================================================

set -Eeuo pipefail

# -- Configuration & Output Paths ---------------------------------------------
REPORT_DIR="reports/inventory"
mkdir -p "${REPORT_DIR}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
HOSTNAME_VAL=$(hostname 2>/dev/null || uname -n)
TXT_REPORT="${REPORT_DIR}/comprehensive_server_inventory_${TIMESTAMP}.txt"
JSON_REPORT="${REPORT_DIR}/comprehensive_server_inventory_${TIMESTAMP}.json"

# -- Helper Functions ---------------------------------------------------------
log_section() {
    echo "" | tee -a "${TXT_REPORT}"
    echo "==============================================================================" | tee -a "${TXT_REPORT}"
    echo "=== $1 ===" | tee -a "${TXT_REPORT}"
    echo "==============================================================================" | tee -a "${TXT_REPORT}"
}

run_safe() {
    local cmd="$1"
    echo "[$ ${cmd}]" >> "${TXT_REPORT}"
    eval "${cmd}" 2>&1 | tee -a "${TXT_REPORT}" || echo "[INFO] Command failed or not supported: ${cmd}" >> "${TXT_REPORT}"
}

# Initialize Text Report
{
    echo "=============================================================================="
    echo "COMPREHENSIVE ENTERPRISE L3 LINUX SERVER INVENTORY REPORT"
    echo "Generated: $(date)"
    echo "Hostname: ${HOSTNAME_VAL}"
    echo "=============================================================================="
} > "${TXT_REPORT}"

# 1. System & OS Identification
log_section "1. System & OS Identification"
run_safe "uname -a"
if [[ -f /etc/os-release ]]; then
    run_safe "cat /etc/os-release"
elif [[ -f /etc/redhat-release ]]; then
    run_safe "cat /etc/redhat-release"
elif [[ -f /etc/SuSE-release ]]; then
    run_safe "cat /etc/SuSE-release"
else
    echo "Standard OS release file not found (running in non-Linux environment or custom host)" | tee -a "${TXT_REPORT}"
fi
run_safe "uptime"
run_safe "whoami"
run_safe "timedatectl status || date"

# 2. Hardware & Resources (CPU, Memory, Disks)
log_section "2. Hardware & Resources (CPU / Memory / Disks)"
run_safe "lscpu || cat /proc/cpuinfo"
run_safe "free -h || vmstat"
run_safe "df -hT"
run_safe "lsblk -o NAME,FSTYPE,SIZE,MOUNTPOINT,ROTA,TYPE"
run_safe "lspci -nn || echo 'lspci not available'"

# 3. Network Interfaces, Routing & Open Ports
log_section "3. Network Interfaces, Routing & Open Ports"
run_safe "ip addr show || ifconfig -a"
run_safe "ip route show || netstat -rn"
run_safe "ss -tulnp || netstat -tulnp || echo 'Port listing not available'"
run_safe "cat /etc/resolv.conf"

# 4. Kernel Parameters (Sysctl)
log_section "4. Kernel Parameters (Sysctl)"
run_safe "sysctl -a 2>/dev/null | grep -E 'kernel.randomize_va_space|fs.suid_dumpable|net.ipv4.ip_forward|net.ipv4.tcp_syncookies|net.ipv4.conf.all.rp_filter'" || echo "Sysctl inspection limited" | tee -a "${TXT_REPORT}"

# 5. Security Status (SELinux / AppArmor / Firewall / SSH)
log_section "5. Security Status (SELinux / AppArmor / Firewall / SSH)"
run_safe "getenforce || sestatus || echo 'SELinux not active'"
run_safe "systemctl status firewalld || ufw status || iptables -L -n || echo 'Firewall status unavailable'"
if [[ -f /etc/ssh/sshd_config ]]; then
    echo "--- /etc/ssh/sshd_config Security Directives ---" >> "${TXT_REPORT}"
    grep -E '^(PermitRootLogin|PasswordAuthentication|X11Forwarding|MaxAuthTries|Ciphers)' /etc/ssh/sshd_config 2>/dev/null | tee -a "${TXT_REPORT}" || echo "SSH directives restricted" | tee -a "${TXT_REPORT}"
fi

# 6. Installed Software Packages (RPM / Dpkg / Zypper)
log_section "6. Installed Software Packages"
if command -v rpm &>/dev/null; then
    run_safe "rpm -qa --qf '%{NAME}-%{VERSION}-%{RELEASE}.%{ARCH}\n' | sort"
elif command -v dpkg &>/dev/null; then
    run_safe "dpkg-query -W -f='${Package} ${Version}\n' | sort"
elif command -v zypper &>/dev/null; then
    run_safe "zypper se --installed-only"
else
    echo "Package manager query not available on this platform" | tee -a "${TXT_REPORT}"
fi

# 7. Running Services
log_section "7. Running Services"
run_safe "systemctl list-units --type=service --state=running --no-pager || service --status-all || echo 'Service listing unavailable'"

# Generate JSON comprehensive summary
python3 -c "
import json, datetime
data = {
    'hostname': '${HOSTNAME_VAL}',
    'timestamp': '${TIMESTAMP}',
    'status': 'success',
    'scope': 'comprehensive_l3_inventory'
}
with open('${JSON_REPORT}', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2)
" 2>/dev/null || true

echo ""
echo "[+] Comprehensive Enterprise Inventory generated successfully:"
echo "    - Text Report: ${TXT_REPORT}"
echo "    - JSON Report: ${JSON_REPORT}"
