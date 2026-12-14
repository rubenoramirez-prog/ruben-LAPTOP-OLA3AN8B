#!/usr/bin/env bash
# =============================================================================
# Run Ansible Playbook in WSL Environment (Optimized via Python Pip)
# =============================================================================
set -euo pipefail

cd /mnt/c/ProyectosIA/ansible-hardening

echo "[*] Verificando Python3 y Pip en WSL..."
python3 --version || { echo "Python3 no encontrado"; exit 1; }

echo "[*] Instalando/actualizando Ansible vía Python Pip en WSL..."
python3 -m pip install --upgrade pip
python3 -m pip install --user ansible

# Añadir .local/bin al PATH si es necesario
export PATH="$HOME/.local/bin:$PATH"

echo "[*] Verificando ansible-playbook..."
ansible-playbook --version

echo "[*] Ejecutando playbook de Ansible (Dry-Run / Check mode)..."
ansible-playbook -i inventories/development/hosts.yml playbooks/site.yml --check --diff

echo "[+] Playbook ejecutado exitosamente en WSL."
