# IBM AIX & Power Systems — Experiencia Profesional

> **Ruben Omar Ramírez Gutiérrez**
> Ingeniero en Computación (UNAM) | Infraestructura Enterprise L3
>
> 5–7 años administrando entornos AIX de misión crítica en el sector financiero mexicano.

---

## Resumen Ejecutivo

Administración avanzada de servidores IBM Power (Power5 a Power8) con AIX 5.3, 6.1 y 7.1/7.2 en ambientes de producción bancaria con requerimientos de alta disponibilidad 24×7, cumplimiento regulatorio y ventanas de mantenimiento mínimas.

Cobertura completa del stack: desde la consola HMC y particionamiento LPAR hasta clustering PowerHA, virtualización de I/O con VIO Server, y tuning de rendimiento con nmon/topas.

---

## Stack Tecnológico

| Capa | Tecnologías |
|------|------------|
| **Hardware** | IBM Power5, Power6, Power7, Power8 — BladeCenter, rack-mount |
| **Sistema Operativo** | AIX 5.3 TL12, AIX 6.1 TL9, AIX 7.1 TL4/TL5, AIX 7.2 |
| **Virtualización** | HMC (Hardware Management Console), LPARs, Micro-Partitioning, DLPAR |
| **I/O Virtual** | VIO Server (VIOS), Virtual SCSI, Virtual Ethernet (SEA), NPIV |
| **Storage** | SAN (FC/FCoE), IBM SVC, DS8000, hdisk management, LVM (AIX), MPIO |
| **Alta Disponibilidad** | PowerHA SystemMirror (HACMP), Resource Groups, Failover Policies |
| **Performance** | nmon, topas, vmstat, iostat, svmon, filemon, kernel tuning |
| **Provisioning** | NIM (Network Install Manager), mksysb, alt_disk_install |
| **Scripting** | KornShell (ksh), Bash, Perl — automatización de tareas operativas |
| **Backup** | TSM (Tivoli Storage Manager), mksysb, savevg |

---

## Áreas de Expertise

### 1. Administración de LPARs & HMC

Gestión completa del ciclo de vida de particiones lógicas en entornos Power:

- Diseño y creación de LPARs (Dedicated / Shared Processor Pools)
- Micro-Partitioning con entitlement fraccional (0.1–4.0 CPU)
- DLPAR (Dynamic LPAR): adición/remoción de CPU, memoria y I/O en caliente
- Perfiles de activación, migración de LPARs entre managed systems
- Administración de múltiples HMC con redundancia
- Capacity Planning: monitoreo de pool utilization, capping y uncapping

```bash
# Ejemplo: crear perfil LPAR con shared processors
mksyscfg -r lpar -m ManagedSystem01 \
  -i "name=LPAR_PROD_DB, profile_name=prod_profile, \
      lpar_env=aixlinux, \
      min_mem=4096, desired_mem=16384, max_mem=32768, \
      proc_mode=shared, min_procs=1, desired_procs=4, max_procs=8, \
      min_proc_units=0.5, desired_proc_units=2.0, max_proc_units=4.0, \
      sharing_mode=uncap, uncap_weight=128"
```

### 2. VIO Server & Virtualización de I/O

Diseño e implementación de infraestructura virtual de I/O para consolidación de servidores:

- Configuración de VIO Server (dual-VIOS para redundancia)
- Virtual SCSI mappings: asignación de LUNs SAN a LPARs cliente
- Shared Ethernet Adapter (SEA) con failover entre VIOS
- NPIV (N-Port ID Virtualization) para acceso directo a SAN desde LPARs
- Troubleshooting de paths (MPIO), re-scan de discos, errlog analysis

```bash
# Mapear LUN SAN a LPAR cliente via Virtual SCSI
mkvdev -vdev hdisk10 -vadapter vhost3 -dev vtscsi_prod_db01

# Verificar mappings activos
lsmap -vadapter vhost3 -npiv
lsmap -vadapter vhost3 -fmt :
```

### 3. PowerHA SystemMirror (HACMP)

Implementación y mantenimiento de clusters de alta disponibilidad para aplicaciones críticas bancarias:

- Diseño de Resource Groups (RG) con políticas de failover/fallback
- Configuración de heartbeat (unicast/multicast) y service IP
- Integración con almacenamiento compartido (Concurrent VG / Enhanced Concurrent)
- Pruebas de failover planificadas en ventanas de mantenimiento
- Resolución de split-brain y troubleshooting de cluster events

```bash
# Verificar estado del cluster
clRGinfo
lssrc -ls clstrmgrES

# Mover resource group manualmente (takeover controlado)
clRGmove -g rg_app_bancaria -n nodo_standby -m takeover
```

### 4. Performance & Tuning

Análisis y optimización de rendimiento en ambientes de alta transaccionalidad:

- **CPU:** Análisis de run queue, context switches, entitlement folding
- **Memoria:** Tuning de VMM (vmo), page space management, large pages, AMSM
- **I/O:** Análisis con filemon/iostat, tune de queue_depth, max_transfer, FC adapter tuning
- **Network:** Tuning de TCP buffers (no), Jumbo Frames, EtherChannel
- **Kernel:** Ajustes con vmo, ioo, schedo, no — documentados y reversibles

```bash
# Snapshot de rendimiento con nmon (captura cada 30s por 24h)
nmon -f -s 30 -c 2880 -m /var/log/nmon

# Diagnóstico rápido de cuellos de botella
topas -P    # Vista por proceso
vmstat 2 10 # CPU + memoria
iostat -DRTl hdisk0 2 5  # I/O detallado por disco
svmon -G    # Uso global de memoria
```

---

## Escenarios Resueltos (Sector Financiero)

| Escenario | Impacto | Resolución |
|-----------|---------|------------|
| Failover no controlado de PowerHA por pérdida de heartbeat | Downtime de aplicación core bancaria | Reconfiguración de network heartbeat a interfaces dedicadas + disk heartbeat como respaldo |
| Degradación de I/O en horarios pico de transacciones | Latencia >50ms en LUNs de base de datos | Análisis con filemon, redistribución de LUNs en pools de SVC, ajuste de queue_depth a 64 |
| LPAR sin memoria disponible durante cierre contable | Out-of-memory en proceso batch crítico | DLPAR de emergencia + tuning de VMM (minperm%, maxclient%) + resize de paging space |
| Migración de AIX 6.1 a 7.1 en ventana de 4 horas | Zero-data-loss requerido por regulación | alt_disk_install + validación pre-migration + rollback plan con mksysb verificado |
| VIO Server con path degradado post-firmware update | Pérdida de redundancia de I/O en 12 LPARs | Re-scan de FC adapters, cfgmgr en VIOS, verificación MPIO en cada LPAR cliente |

---

## Herramientas de Diagnóstico — Quick Reference

```bash
# === SISTEMA ===
oslevel -s                     # Nivel exacto de AIX (TL + SP)
lsconf                        # Hardware summary
prtconf                       # Configuración detallada
errpt -a | head -80           # Últimos errores del sistema
snap -r                       # Reset snap data
snap -gc                      # Generar snap para IBM Support

# === LVM & STORAGE ===
lspv                          # Physical volumes
lsvg -l rootvg                # Logical volumes en rootvg
lspath -l hdisk0               # Paths SAN (MPIO)
bootinfo -s hdisk0             # Tamaño de disco en MB

# === NETWORK ===
netstat -in                   # Interfaces y estadísticas
entstat -d ent0               # Estadísticas detalladas de adapter
lsattr -El ent0               # Atributos de interfaz

# === PERFORMANCE ===
lparstat 2 5                  # Estadísticas de LPAR (CPU, entitlement)
mpstat 2 5                    # Per-processor stats
ps aux | sort -nrk4 | head    # Top consumers de memoria
```

---

## Certificaciones & Formación Relacionada

- Ingeniero en Computación — UNAM
- Experiencia práctica equivalente a IBM Certified System Administrator (AIX)
- Operación bajo frameworks ITIL para gestión de incidentes y cambios en banca

---

## Transición Tecnológica

La experiencia en AIX/Power sentó las bases de la mentalidad de infraestructura enterprise que hoy aplico en:

| Concepto AIX | Equivalente Moderno | Aplicación Actual |
|-------------|---------------------|-------------------|
| LPARs / Micro-Partitioning | VMs / Containers (KVM, Podman) | Arquitecturas cloud híbridas |
| PowerHA / HACMP | Pacemaker / HAProxy / K8s HA | Clusters RHEL con alta disponibilidad |
| NIM Server | Satellite / Ansible + Kickstart | Provisioning automatizado masivo |
| VIO Server | SR-IOV / virtio / OVS | Virtualización de red moderna |
| nmon / topas | Prometheus / Grafana / node_exporter | Observabilidad y alerting |
| LVM (AIX) | LVM2 (Linux) / Stratis | Gestión de almacenamiento |
| ksh scripting | Bash + Python + Ansible | Automatización idempotente |

---

## Contacto

**Ruben Omar Ramírez Gutiérrez**
Ingeniero en Computación (UNAM) | Infrastructure L3 | Coach de Running

- Stack actual: RHEL, Terraform, Ansible, Python, FastAPI
- Enfoque: Infraestructura enterprise, automatización, nube híbrida

---

*Documentación creada como parte del portfolio técnico profesional.*
*Última actualización: Noviembre 2026*
