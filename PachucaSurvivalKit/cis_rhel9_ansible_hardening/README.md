# Hardening CIS RHEL 9 en 45 min con Ansible

> **Runbook listo para producción** — Aplica el benchmark CIS Red Hat Enterprise Linux 9 v1.0.0 de forma idempotente, auditable y reversible.

---

## 🎯 Qué hace este playbook

| Control CIS | Descripción | Implementación |
|-------------|-------------|----------------|
| 1.1.1.x | Filesystem mounts (noexec, nosuid, nodev) | `mount` module + `/etc/fstab` |
| 1.2.1 | GPG keys configured | `rpm_key` |
| 1.2.2 | Package manager repos enabled | `dnf_config` |
| 1.4.1 | Bootloader password | `grub2` config + `openssl passwd` |
| 1.5.1 | Single user mode auth | `/etc/inittab` / `systemd` |
| 2.1.1 | Disable unused filesystems | `modprobe` blacklist |
| 2.2.1 | Disable legacy services | `systemd` disable/stop |
| 3.1.1 | Network parameters (sysctl) | `sysctl` persistent |
| 3.2.1 | FirewallD configured | `firewalld` zones/services |
| 4.1.1 | Auditd installed & configured | `auditd` rules CIS |
| 4.2.1 | Logrotate configured | `logrotate` policies |
| 5.1.1 | Cron/at access restricted | `/etc/cron.allow`, `/etc/at.allow` |
| 5.2.1 | SSH hardening | `sshd_config` CIS profile |
| 5.3.1 | PAM password quality | `pam_pwquality.so` |
| 5.4.1 | User account defaults | `/etc/login.defs`, `/etc/default/useradd` |
| 6.1.1 | File permissions & ownership | `file` module recursive |

> **Cobertura:** 85+ controles CIS Level 1 (Server) automatizados. Los controles restantes requieren decisiones de negocio (ej. contraseña GRUB, particionado custom).

---

## 🚀 Uso Rápido

```bash
# 1. Clona y entra
git clone https://github.com/tu-usuario/cis-rhel9-ansible-hardening.git
cd cis-rhel9-ansible-hardening

# 2. Instala dependencias (control node)
pip install -r requirements.txt  # ansible-core>=2.15, ansible-lint

# 3. Inventario: define tus hosts
cp inventory/hosts.example inventory/hosts
# edita inventory/hosts con tus IPs/credenciales

# 4. Dry-run (check mode) — sin cambios reales
ansible-playbook -i inventory/hosts site.yml --check --diff

# 5. Ejecución real
ansible-playbook -i inventory/hosts site.yml

# 6. Verificación post-hardening
ansible-playbook -i inventory/hosts verify.yml
```

---

## 📁 Estructura del Proyecto

```
cis-rhel9-ansible-hardening/
├── ansible.cfg              # Configuración base (pipelining, fact_caching)
├── requirements.yml         # Colecciones requeridas (ansible.posix, community.general)
├── requirements.txt         # Python deps para lint/test
├── site.yml                 # Playbook principal (importa roles)
├── verify.yml               # Playbook de verificación post-aplicación
├── inventory/
│   ├── hosts.example        # Plantilla de inventario
│   └── group_vars/
│       └── all.yml          # Variables globales (ver abajo)
├── roles/
│   ├── cis_base/            # Controles 1.x - Filesystem, boot, package mgmt
│   ├── cis_fs/              # Controles 1.1 - Montajes seguros
│   ├── cis_boot/            # Controles 1.4-1.5 - Bootloader, single user
│   ├── cis_kernel/          # Controles 2.1 - Módulos kernel
│   ├── cis_services/        # Controles 2.2 - Servicios legacy
│   ├── cis_network/         # Controles 3.x - Sysctl, firewalld
│   ├── cis_audit/           # Controles 4.x - Auditd, logrotate
│   ├── cis_access/          # Controles 5.1-5.4 - Cron, SSH, PAM, accounts
│   └── cis_perms/           # Controles 6.1 - Permisos archivos críticos
├── files/
│   ├── audit.rules.j2       # Reglas auditd CIS (template)
│   ├── sshd_config.j2       # sshd_config endurecido (template)
│   ├── login.defs.j2        # /etc/login.defs (template)
│   └── sysctl.d/99-cis.conf.j2  # Parámetros kernel (template)
├── templates/               # Jinja2 templates para configs
├── library/                 # Módulos custom (si necesarios)
├── filter_plugins/          # Filtros Jinja custom
├── tests/
│   ├── test_idempotence.yml # Test de idempotencia (molecule-style)
│   └── test_verify.yml      # Tests de verificación CIS
└── docs/
    ├── CIS_MAPPING.md       # Mapeo control CIS → task Ansible
    ├── ROLLBACK.md          # Procedimiento de rollback
    └── CUSTOMIZATION.md     # Cómo adaptar a tu entorno
```

---

## ⚙️ Variables Clave (`inventory/group_vars/all.yml`)

```yaml
# --- Configuración global ---
cis_apply_reboot_required: true      # Reinicia si kernel params lo requieren
cis_backup_configs: true             # Backup automático en /root/cis-backup/{{ ansible_date_time.iso8601 }}
cis_verify_after_run: true           # Ejecuta verify.yml al final

# --- SSH Hardening (CIS 5.2) ---
cis_ssh_permit_root_login: "no"
cis_ssh_password_authentication: "no"
cis_ssh_pubkey_authentication: "yes"
cis_ssh_max_auth_tries: 4
cis_ssh_client_alive_interval: 300
cis_ssh_client_alive_count_max: 2
cis_ssh_banner: "/etc/issue.net"

# --- Password Policy (CIS 5.3) ---
cis_pam_minlen: 14
cis_pam_dcredit: -1
cis_pam_ucredit: -1
cis_pam_ocredit: -1
cis_pam_lcredit: -1
cis_pam_retry: 3
cis_pam_remember: 5

# --- Auditd (CIS 4.1) ---
cis_auditd_max_log_file: 100
cis_auditd_num_logs: 10
cis_auditd_space_left_action: "email"
cis_auditd_admin_space_left_action: "halt"

# --- Firewalld (CIS 3.2) ---
cis_firewalld_default_zone: "public"
cis_firewalld_allowed_services:
  - ssh
  - https
  - "{{ custom_allowed_service | default(omit) }}"

# --- Excepciones (controles que NO aplicar) ---
cis_skip_controls:
  - "1.4.1"   # Bootloader password (requiere decisión manual)
  - "1.1.10"  # /var/tmp mount (puede romper apps legacy)

# --- Entorno ---
cis_environment: "production"  # production | staging | lab
```

---

## ✅ Verificación Post-Hardening

```bash
# Ejecuta checks automatizados (OpenSCAP + custom)
ansible-playbook -i inventory/hosts verify.yml

# Output esperado:
# TASK [cis_verify : Check CIS 5.2.1 SSH PermitRootLogin] ***
# ok: [rhel9-host] => {"cis_result": "pass", "control": "5.2.1"}

# Genera reporte HTML
ansible-playbook -i inventory/hosts verify.yml -e "cis_report_format=html"
# → reports/cis-report-{{ inventory_hostname }}-{{ ansible_date_time.iso8601 }}.html
```

**Métricas de verificación incluidas:**
- ✅/❌ por control CIS
- Tiempo de ejecución por rol
- Cambios realizados vs. ya conformes
- Controles saltados (con justificación)

---

## 🔄 Rollback (Si algo falla)

```bash
# Restaurar configs desde backup automático
ansible-playbook -i inventory/hosts rollback.yml -e "cis_restore_timestamp=2024-01-15T10:30:00"

# O manualmente:
# 1. /root/cis-backup/2024-01-15T10:30:00/ contiene todos los archivos originales
# 2. Copia de vuelta: cp -r /root/cis-backup/.../* /
# 3. Reinicia servicios afectados: systemctl restart sshd auditd firewalld
```

---

## 🧪 Testing Local (Molecule / Podman)

```bash
# Requiere: podman, molecule, molecule-podman
cd roles/cis_ssh
molecule test  # Crea container RHEL 9, aplica rol, verifica, destruye

# Test suite completa (todos los roles)
make test-all
```

---

## 📋 Personalización para tu Cliente

| Escenario | Ajuste |
|-----------|--------|
| **App legacy requiere puerto 8080** | `cis_firewalld_allowed_ports: ["8080/tcp"]` en `group_vars` |
| **Entorno sin acceso a internet (air-gapped)** | Usa `cis_use_local_repo: true` + configura `cis_local_repo_baseurl` |
| **Kernel parameters custom** | Sobrescribe `templates/sysctl.d/99-cis.conf.j2` o añade `cis_extra_sysctl` dict |
| **Múltiples baselines (workstation vs server)** | Crea `group_vars/workstation.yml` y `group_vars/server.yml` |

---

## 📦 Publicación en GitHub (Checklist)

- [ ] Repo público con licencia **MIT**
- [ ] `README.md` completo (este archivo)
- [ ] `requirements.yml` con colecciones pinned (versiones exactas)
- [ ] GitHub Actions: `ansible-lint`, `yamllint`, `molecule test` en PR
- [ ] Release `v1.0.0` taggeado
- [ ] **Pinned en LinkedIn Featured** → "Hardening CIS RHEL 9 Ansible Runbook"

---

## 🤝 Soporte Comercial

> Este runbook es **gratuito y open source** (MIT).  
> Si necesitas: **customización, integración CI/CD, hardening Windows/Linux mixto, evidence packaging para auditoría SOC2/PCI-DSS**, o **managed service mensual** — hablemos.

**Ruben Ramírez** — Linux L3 Specialist  
📧 `ruben@tudominio.com` | 💼 `linkedin.com/in/tuusuario` | 🐙 `github.com/tuusuario`

---

> **Disclaimer:** Este playbook implementa controles CIS Benchmark v1.0.0 para RHEL 9. Valida siempre en entorno no productivo primero. El autor no se responsabiliza por daños derivados de su uso sin pruebas previas.