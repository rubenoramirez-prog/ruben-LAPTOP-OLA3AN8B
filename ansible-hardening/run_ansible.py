import os
import sys
import locale

# Forzar codificación UTF-8 para satisfacer la verificación de Ansible en Windows
if hasattr(locale, 'getpreferredencoding'):
    locale.getpreferredencoding = lambda *args: 'UTF-8'
if hasattr(locale, 'getencoding'):
    locale.getencoding = lambda: 'UTF-8'

# Parche robusto para evitar OSError [WinError 87] en entornos no interactivos de Windows
if hasattr(os, 'get_blocking'):
    orig_get_blocking = os.get_blocking
    def safe_get_blocking(fd):
        try:
            return orig_get_blocking(fd)
        except (OSError, ValueError):
            return True
    os.get_blocking = safe_get_blocking

from ansible.cli.playbook import PlaybookCLI

if __name__ == '__main__':
    args = sys.argv[1:] if len(sys.argv) > 1 else ['-i', 'inventories/development/hosts.yml', 'playbooks/site.yml', '--check']
    sys.argv = ['ansible-playbook'] + args

    print(f"[*] Ejecutando Ansible Playbook con argumentos: {sys.argv[1:]}")
    cli = PlaybookCLI(sys.argv)
    cli.run()
