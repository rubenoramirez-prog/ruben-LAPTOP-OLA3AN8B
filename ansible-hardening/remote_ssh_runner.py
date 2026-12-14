import paramiko
import os
import sys

HOST = "172.28.101.55"
USERS = ["ruben", "rubeno"]
PASSWORD = os.environ.get("SSH_PASSWORD", "") # Si hay contraseña o clave SSH

def run_remote_hardening():
    client = paramiko.SSHClient()
    client.set_missing_host_key_policy(paramiko.AutoAddPolicy())

    connected = False
    active_user = None

    for user in USERS:
        print(f"[*] Intentando conectar a {HOST} como usuario '{user}'...")
        try:
            # Intentar clave SSH por defecto o autenticación sin contraseña / agente
            client.connect(HOST, username=user, timeout=10)
            connected = True
            active_user = user
            print(f"[+] Conexión exitosa a {HOST} como '{user}'")
            break
        except Exception as e:
            print(f"[-] Falló conexión con usuario '{user}': {e}")

    if not connected:
        print("[!] No se pudo establecer conexión SSH con las credenciales por defecto.")
        print("    Asegúrate de tener configurada tu clave SSH o el agente SSH.")
        return False

    # Ejecutar comandos de auditoría e inventario remoto en el servidor Linux
    commands = [
        "uname -a",
        "cat /etc/os-release",
        "uptime",
        "sudo sysctl -a | grep -E 'kernel.randomize_va_space|fs.suid_dumpable'",
        "sudo systemctl status sshd || true"
    ]

    for cmd in commands:
        print(f"\n[>] Ejecutando: {cmd}")
        stdin, stdout, stderr = client.exec_command(cmd)
        out = stdout.read().decode('utf-8', errors='ignore')
        err = stderr.read().decode('utf-8', errors='ignore')
        if out:
            print(out)
        if err:
            print(f"STDERR: {err}")

    client.close()
    return True

if __name__ == "__main__":
    run_remote_hardening()
