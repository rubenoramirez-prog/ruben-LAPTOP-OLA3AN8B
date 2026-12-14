#!/usr/bin/env bash
# ==============================================================================
# Enterprise Linux Server Information & Inventory Gatherer
# Author: Ruben Omar Ramírez Gutiérrez (Coach Ruben Ramírez)
# Standards: L3 Enterprise Infrastructure / Agentless / JSON & Text Reporting
# ==============================================================================

set -uo pipefail

# Colors
C_RED='\033[0;31m'
C_GREEN='\033[0;32m'
C_YELLOW='\033[1;33m'
C_BLUE='\033[0;34m'
C_CYAN='\033[0;36m'
C_RESET='\033[0m'

REPORTS_DIR="reports/inventory"
TIMESTAMP="$(date +'%Y%m%d_%H%M%S')"
REPORT_TXT="${REPORTS_DIR}/server_inventory_${TIMESTAMP}.txt"
REPORT_JSON="${REPORTS_DIR}/server_inventory_${TIMESTAMP}.json"

mkdir -p "$REPORTS_DIR"

log_info() {
    echo -e "${C_GREEN}[INFO] $(date '+%Y-%m-%d %H:%M:%S') — $1${C_RESET}"
}

log_section() {
    echo -e "\n${C_CYAN}=== $1 ===${C_RESET}"
}

echo "=============================================================================="
echo "          ENTERPRISE LINUX SERVER INFORMATION & INVENTORY GATHERER            "
echo "=============================================================================="

{
    echo "=============================================================================="
    echo "ENTERPRISE LINUX SERVER INVENTORY REPORT"
    echo "Generated: $(date)"
    echo "Hostname: $(hostname)"
    echo "=============================================================================="
} > "$REPORT_TXT"

gather_system_info() {
    log_section "1. System & OS Identification"
    {
        echo "=== OS RELEASE ==="
        if [ -f /etc/os-release ]; then
            cat /etc/os-release
        else
            echo "OS release file not found (non-Linux environment)"
        fi
        echo "=== KERNEL ==="
        uname -r
        echo "=== ARCHITECTURE ==="
        uname -m
        echo "=== UPTIME ==="
        uptime 2>/dev/null || echo "uptime not available"
    } | tee -a "$REPORT_TXT"
}

gather_hardware_info() {
    log_section "2. Hardware & Resources (CPU / Memory / Disks)"
    {
        echo "=== CPU INFO ==="
        lscpu 2>/dev/null || grep "model name" /proc/cpuinfo 2>/dev/null | head -n 1 || echo "CPU info not available"
        echo "=== MEMORY INFO ==="
        free -h 2>/dev/null || vm_stat 2>/dev/null || echo "Memory info not available"
        echo "=== DISK USAGE ==="
        df -h 2>/dev/null || echo "Disk info not available"
    } | tee -a "$REPORT_TXT"
}

gather_network_info() {
    log_section "3. Network Interfaces & Routing"
    {
        echo "=== IP ADDRESSES ==="
        ip addr show 2>/dev/null || ifconfig -a 2>/dev/null || echo "Network interfaces not available"
        echo "=== ROUTING TABLE ==="
        ip route show 2>/dev/null || netstat -rn 2>/dev/null || echo "Routing table not available"
        echo "=== OPEN PORTS / LISTENING SERVICES ==="
        ss -tuln 2>/dev/null || netstat -tuln 2>/dev/null || echo "Listening ports not available"
    } | tee -a "$REPORT_TXT"
}

gather_security_status() {
    log_section "4. Security Status (SELinux / Firewall / SSH)"
    {
        echo "=== SELINUX STATUS ==="
        getenforce 2>/dev/null || echo "SELinux not installed or active"
        echo "=== FIREWALL STATUS ==="
        if command -v systemctl &>/dev/null; then
            systemctl is-active firewalld 2>/dev/null && firewall-cmd --state 2>/dev/null || echo "Firewalld inactive or not used"
        else
            echo "systemctl not available"
        fi
        echo "=== SSH ROOT LOGIN STATUS ==="
        if [ -f /etc/ssh/sshd_config ]; then
            grep -i "^PermitRootLogin" /etc/ssh/sshd_config 2>/dev/null || echo "Not found in sshd_config"
        else
            echo "sshd_config not found"
        fi
    } | tee -a "$REPORT_TXT"
}

gather_services_info() {
    log_section "5. Running Services"
    {
        if command -v systemctl &>/dev/null; then
            systemctl list-units --type=service --state=running --no-pager 2>/dev/null || true
        else
            echo "systemctl services list not available"
        fi
    } | tee -a "$REPORT_TXT"
}

# Run all gathering steps
gather_system_info
gather_hardware_info
gather_network_info
gather_security_status
gather_services_info

log_info "Inventory gathering completed successfully."
log_info "Text report saved to: ${REPORT_TXT}"

# Generate basic JSON export
OS_NAME=$(if [ -f /etc/os-release ]; then grep '^PRETTY_NAME' /etc/os-release | cut -d= -f2 | tr -d '"'; else echo 'Non-Linux'; fi)
cat << EOF > "$REPORT_JSON"
{
  "hostname": "$(hostname)",
  "timestamp": "${TIMESTAMP}",
  "os": "${OS_NAME}",
  "kernel": "$(uname -r)",
  "arch": "$(uname -m)",
  "status": "success"
}
EOF

log_info "JSON report saved to: ${REPORT_JSON}"
