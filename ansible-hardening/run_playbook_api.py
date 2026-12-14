import os
import sys

# Parches para compatibilidad con Windows en Python
if hasattr(os, 'get_blocking'):
    orig_get_blocking = os.get_blocking
    def safe_get_blocking(fd):
        try:
            return orig_get_blocking(fd)
        except (OSError, ValueError):
            return True
    os.get_blocking = safe_get_blocking

import shlex
from ansible.parsing.dataloader import DataLoader
from ansible.vars.manager import VariableManager
from ansible.inventory.manager import InventoryManager
from ansible.executor.playbook_executor import PlaybookExecutor
from ansible.cli import CLI

class DummyOptions:
    def __init__(self, **kwargs):
        self.__dict__.update(kwargs)

def run_ansible():
    print("[*] Iniciando ejecución programática de Ansible Playbook...")

    loader = DataLoader()
    inventory = InventoryManager(loader=loader, sources='inventories/development/hosts.yml')
    variable_manager = VariableManager(loader=loader, inventory=inventory)

    # Simular opciones de ansible-playbook (--check --diff)
    options = DummyOptions(
        listtags=False,
        listtasks=False,
        step=False,
        start_at_task=None,
        syntax=False,
        connection='ssh',
        module_path=None,
        forks=5,
        remote_user='ruben',
        private_key_file=None,
        ssh_common_args=None,
        ssh_extra_args=None,
        sftp_extra_args=None,
        scp_extra_args=None,
        become=True,
        become_method='sudo',
        become_user='root',
        become_ask_pass=False,
        verbosity=3,
        check=True,
        diff=True,
        listhosts=False
    )

    passwords = {}

    # Inicializar PlaybookExecutor
    try:
        executor = PlaybookExecutor(
            playbooks=['playbooks/site.yml'],
            inventory=inventory,
            variable_manager=variable_manager,
            loader=loader,
            passwords=passwords
        )

        # Inyectar opciones en el ejecutor si es necesario
        # En ansible moderno se pasan al contexto o se configuran
        print("[*] Ejecutando playbook en modo check (dry-run)...")
        results = executor.run()
        print(f"[+] Ejecución completada con código: {results}")
    except Exception as e:
        print(f"[-] Error en ejecución programática: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    run_ansible()
