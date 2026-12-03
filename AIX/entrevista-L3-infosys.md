# Preparación Entrevista L3 AIX/Linux — Infosys (155580BR)

> **Objetivo:** Dominar las 3 áreas críticas del JD: PowerPath→MPIO, VIOS Upgrades, NIM Administration.
> Nivel esperado: L3 — no solo saber ejecutar, sino **explicar el por qué, planificar el rollback y liderar la ejecución.**

---

## 🔴 BLOQUE 1: Migración PowerPath v7 → MPIO (El tema estrella)

Este es el tema que el JD menciona **dos veces**. Van a preguntar a fondo.

### Contexto que debes conocer

- **PowerPath** (EMC/Dell) es un driver de multipathing propietario que gestiona paths a LUNs en storage EMC (VMAX, PowerMax, Unity, VNX).
- **MPIO** (AIX nativo) es el Subsistema de Multipathing incluido en AIX — SDDPCM (IBM) o AIX native PCM (Path Control Module).
- **¿Por qué migrar?** EMC anunció End of Support de PowerPath en AIX. Los clientes bancarios deben migrar a MPIO nativo antes del fin de soporte.

---

### Pregunta 1: "Explícame el proceso de migración de PowerPath a MPIO en AIX. ¿Cómo lo planificas?"

**Respuesta esperada (estructura):**

```
FASE 1 — Discovery & Assessment
├── Inventario de LUNs bajo PowerPath (powermt display dev=all)
├── Mapeo de hdisks PowerPath → LUNs reales (WWN, storage serial)
├── Identificar Volume Groups afectados
├── Documentar configuración actual de políticas (round-robin, failover)
└── Verificar compatibilidad de AIX TL/SP con SDDPCM o PCM nativo

FASE 2 — Preparación
├── Instalar filesets de MPIO/PCM (devices.fcp.disk.*, devices.sddpcm.*)
├── Tomar mksysb de respaldo completo
├── Coordinar ventana de mantenimiento con dueños de aplicación
├── Preparar plan de rollback documentado
└── Validar que VIO Server expone LUNs correctamente

FASE 3 — Ejecución (por LPAR, una a la vez)
├── Detener aplicaciones y desmontar filesystems
├── Exportar/Variar off los Volume Groups
├── Remover dispositivos PowerPath (emcpadm deinstall)
├── Ejecutar cfgmgr para que AIX descubra discos en modo MPIO nativo
├── Verificar paths con lspath (deben aparecer Enabled)
├── Re-importar VGs con importvg -y <vgname> <nuevo_hdisk>
├── Montar filesystems, iniciar aplicaciones
└── Validar I/O y performance

FASE 4 — Post-migración
├── Monitorear errpt por 48-72 horas
├── Validar que no haya path flapping
├── Confirmar políticas de multipathing (lsattr -El hdiskX)
├── Actualizar CMDB/ServiceNow
└── Documentar en Knowledge Article
```

### Pregunta 2: "¿Qué pasa si después de remover PowerPath, cfgmgr no descubre los discos en modo MPIO?"

**Respuesta:**
1. Verificar que los filesets de PCM están instalados: `lslpp -l devices.fcp.disk.* devices.sddpcm.*`
2. Verificar que el FC adapter ve las LUNs: `fcstat fcsX` — buscar Login Status
3. Forzar re-scan: `cfgmgr -vl fcsX`
4. Revisar si el ODM tiene entradas huérfanas de PowerPath: `lsdev -Cc disk` — buscar estado Defined
5. Si los discos aparecen como `Defined`: `chdev -l hdiskX -a reserve_policy=no_reserve` y luego `mkdev -l hdiskX`
6. Peor caso: `rmdev -dl hdiskX` y volver a correr `cfgmgr`

### Pregunta 3: "¿Cómo verificas que el multipathing MPIO está funcionando correctamente después de la migración?"

```bash
# Ver todos los paths de un disco
lspath -l hdisk5
# Salida esperada:
# Enabled hdisk5 fscsi0
# Enabled hdisk5 fscsi1

# Ver política de path (round_robin, failover, etc.)
lsattr -El hdisk5 | grep -i algorithm
# Salida: algorithm  round_robin  Algorithm  True

# Ver estadísticas de I/O por path
lspath -l hdisk5 -s enabled -F "name parent status"

# Forzar failover de prueba (marcar path como failed)
chpath -l hdisk5 -p fscsi0 -s disable
# Verificar que I/O sigue por el otro path
iostat -DRTl hdisk5 2 3
# Rehabilitar
chpath -l hdisk5 -p fscsi0 -s enable
```

### Pregunta 4: "¿Qué riesgos principales tiene esta migración en un ambiente bancario?"

| Riesgo | Mitigación |
|--------|-----------|
| Pérdida de acceso a LUNs durante la migración | Mksysb previo + alt_disk como rollback inmediato |
| Cambio de hdisk numbering post-migración | Documentar mapeo previo WWN→hdisk, usar importvg por PVID |
| Aplicaciones con paths hardcodeados a hdisk específicos | Audit previo de configs de app/middleware que referencien hdisks |
| Performance diferente con política MPIO default vs PowerPath | Benchmark pre/post, ajustar algorithm y queue_depth |
| VG no importa porque PVID no matchea | Usar `importvg -y vgname -L <PVID> hdiskX` |

### Pregunta 5: "¿Cuál es la diferencia entre SDDPCM y el PCM nativo de AIX?"

| Aspecto | SDDPCM (IBM) | PCM Nativo AIX |
|---------|-------------|----------------|
| **Proveedor** | IBM (para storage IBM: DS8k, SVC, FlashSystem) | AIX built-in |
| **Instalación** | Fileset separado: `devices.sddpcm.*` | Incluido en AIX base |
| **Storage soportado** | Solo IBM | Genérico (EMC, HDS, NetApp via ODM rules) |
| **Naming** | hdisk con PCM attributes | hdisk estándar |
| **Comando diag** | `pcmpath query device` | `lspath`, `lsattr` |
| **Recomendación 2026** | IBM recomienda migrar a PCM nativo en AIX 7.2+/7.3 | Dirección estratégica de IBM |

---

## 🟡 BLOQUE 2: VIOS Upgrades (Virtual I/O Server)

### Pregunta 6: "Describe el proceso de upgrade de VIOS 3.x a 4.x en un entorno de producción con dual-VIOS."

**Respuesta estructurada:**

```
PRE-REQUISITOS
├── Verificar compatibilidad VIOS 4.x con firmware del Power (requiere FW específico)
├── Verificar que TODAS las LPARs cliente tienen dual-VIOS (redundancia)
├── Documentar TODOS los mappings: lsmap -vadapter vhostX -npiv / lsmap -all
├── Verificar estado de SEA failover: entstat -d entX
├── Tomar backup: backupios -file /mnt/nfs/vios_backup.mksysb
└── Coordinar con storage team: no cambios en zoning durante ventana

EJECUCIÓN (Método rolling — un VIOS a la vez)
│
├── VIOS-1 (Primario):
│   ├── Verificar que VIOS-2 está tomando todo el I/O
│   │   └── En cada LPAR cliente: lspath -l hdiskX → confirmar paths por fscsi del VIOS-2
│   ├── Ejecutar upgrade:
│   │   ├── updateios -accept -install -dev /mnt/nfs/VIOS4_image/
│   │   └── O via HMC: "Update Virtual I/O Server"
│   ├── Reboot VIOS-1
│   ├── Post-check:
│   │   ├── ioslevel → confirmar versión nueva
│   │   ├── lsmap -all → confirmar mappings restaurados
│   │   └── En cada LPAR: lspath → paths re-enabled por VIOS-1
│   └── Monitorear 24-48h
│
└── VIOS-2 (Secundario):
    └── Repetir el mismo proceso una vez VIOS-1 estable
```

### Pregunta 7: "¿Qué haces si después del upgrade de VIOS, las LPARs cliente pierden paths?"

**Respuesta (troubleshooting flow):**

```bash
# 1. En el VIOS: verificar que los virtual adapters están Online
lsdev -type adapter | grep -i vhost

# 2. Verificar mappings
lsmap -vadapter vhost0 -fmt ":"

# 3. Si los mappings se perdieron → recrear
mkvdev -vdev hdisk10 -vadapter vhost0 -dev vtscsi_lpar01_db

# 4. En la LPAR cliente: forzar redescubrimiento
cfgmgr -vl vscsiX
lspath   # Deben reaparecer los paths

# 5. Si el disco aparece como "Defined" en la LPAR:
rmdev -l hdiskX
cfgmgr
# O forzar:
mkdev -l hdiskX

# 6. Verificar que SEA (red) está funcionando
# En VIOS:
entstat -d entX | grep "State"
# Debe decir PRIMARY o BACKUP según corresponda
```

### Pregunta 8: "¿Cómo preparas el rollback de un VIOS upgrade?"

| Método | Cuándo usarlo | Comando |
|--------|--------------|---------|
| **alt_disk_install** | Rollback rápido sin reinstalar | `alt_rootvg_op -X altinst_rootvg` → boot de alt_disk |
| **backupios** | Restauración completa desde NFS | `backupios -file /mnt/nfs/vios3_backup.mksysb` |
| **HMC snapshot** | Si el managed system soporta snapshots | Desde HMC GUI |
| **Reinstall + restore mappings** | Peor caso | NIM install + script de re-creación de mappings |

**Key point para la entrevista:** Siempre tener un script que capture y re-cree todos los mappings:
```bash
# Captura pre-upgrade (guardar output)
lsmap -all -npiv -fmt ":" > /tmp/vios_mappings_pre.txt
lsmap -all -fmt ":" >> /tmp/vios_mappings_pre.txt
lsdev -virtual > /tmp/vios_vdevs_pre.txt
```

---

## 🟢 BLOQUE 3: NIM (Network Installation Manager)

### Pregunta 9: "¿Cómo configuras un NIM server para hacer un upgrade masivo de AIX 7.1 a 7.2 en 50 LPARs?"

**Respuesta:**

```
SETUP DEL NIM MASTER
├── Instalar fileset bos.sysmgt.nim.*
├── Configurar NIM master: smitty nim_config_env
├── Crear recursos:
│   ├── lpp_source: imagen AIX 7.2 TL5 SP4
│   │   └── nim -o define -t lpp_source -a source=/mnt/aix72 -a server=master \
│   │       -a location=/nim/lpp_source/aix72tl5sp4 lpp_aix72tl5sp4
│   ├── SPOT (Shared Product Object Tree):
│   │   └── nim -o define -t spot -a source=lpp_aix72tl5sp4 \
│   │       -a location=/nim/spot/aix72tl5sp4 -a server=master spot_aix72tl5sp4
│   ├── mksysb resource (para cloning):
│   │   └── nim -o define -t mksysb -a source=lpar_golden \
│   │       -a location=/nim/mksysb/golden_aix72.mksysb -a server=master mksysb_golden
│   └── script resource (post-install customization):
│       └── nim -o define -t script -a location=/nim/scripts/post_config.sh script_post
│
├── Registrar clientes NIM:
│   └── nim -o define -t standalone -a platform=chrp -a if1="find_net ent0 0" \
│       -a netboot_kernel=64 lpar_prod_01
│
└── Ejecutar upgrade:
    └── nim -o cust -a lpp_source=lpp_aix72tl5sp4 -a installp_flags="-acgXY" \
        -a fixes=update_all lpar_prod_01
```

### Pregunta 10: "¿Cuál es la diferencia entre una instalación NIM rte, mksysb y spot?"

| Tipo | Qué es | Cuándo se usa |
|------|--------|--------------|
| **rte (Runtime Environment)** | Instalación fresh desde lpp_source | Server builds nuevos, estándar corporativo |
| **mksysb** | Imagen clon de un sistema existente (golden image) | Despliegue masivo de LPARs idénticas |
| **SPOT** | Directorio NFS-exportado con el BOS para netboot | Requerido para cualquier operación NIM remota |
| **cust (customization)** | Push de updates/TL/SP a un sistema existente | Patching masivo, upgrades de TL |

### Pregunta 11: "Un NIM push de updates falla a mitad del proceso. ¿Qué haces?"

```bash
# 1. Verificar estado NIM del cliente
lsnim -l lpar_prod_01
# Buscar: Cstate = "ready for a NIM operation" o "BOS installation has been enabled"

# 2. Si quedó en estado inconsistente:
nim -Fo reset lpar_prod_01
nim -Fo deallocate -a subclass=all lpar_prod_01

# 3. Verificar conectividad NIM
nimclient -P  # Desde el cliente — debe resolver al NIM master
ping -c 3 nim_master

# 4. Revisar logs
# En NIM master: /var/adm/ras/nim.installp
# En cliente: /var/adm/ras/nim.log, installp.log

# 5. Si el sistema quedó con installp a medias:
installp -C   # Cleanup de instalaciones incompletas
oslevel -s     # Verificar nivel actual

# 6. Re-intentar
nim -o cust -a lpp_source=lpp_aix72tl5sp4 -a installp_flags="-acgXY" \
    -a fixes=update_all lpar_prod_01
```

### Pregunta 12: "¿Cómo automatizas el patching de 50 LPARs con NIM?"

```bash
#!/bin/ksh
# nim_mass_patch.ksh — Patching masivo via NIM
# Uso: ./nim_mass_patch.ksh <lpp_source_name> <machine_list_file>

LPP_SOURCE=$1
MACHINE_LIST=$2
LOG="/var/log/nim_patch_$(date +%Y%m%d).log"

while read LPAR; do
    echo "=== $(date): Iniciando patch de $LPAR ===" >> $LOG

    # Verificar que el cliente está reachable
    ping -c 2 $LPAR > /dev/null 2>&1
    if [ $? -ne 0 ]; then
        echo "ERROR: $LPAR no responde a ping. Saltando." >> $LOG
        continue
    fi

    # Reset estado NIM si es necesario
    nim -Fo reset $LPAR 2>/dev/null
    nim -Fo deallocate -a subclass=all $LPAR 2>/dev/null

    # Ejecutar customization (update_all)
    nim -o cust -a lpp_source=$LPP_SOURCE \
        -a installp_flags="-acgXY" \
        -a fixes=update_all $LPAR >> $LOG 2>&1

    if [ $? -eq 0 ]; then
        echo "OK: $LPAR patcheado exitosamente." >> $LOG
    else
        echo "FAIL: $LPAR falló. Revisar logs." >> $LOG
    fi
done < $MACHINE_LIST
```

---

## 🔵 BLOQUE 4: Preguntas de Liderazgo L3 / ITSM

Estas NO son técnicas pero las **van a preguntar** porque el rol es de liderazgo.

### Pregunta 13: "Describe un Major Incident que lideraste y cómo lo resolviste."

**Framework STAR para responder:**

- **Situation:** Ambiente bancario, PowerHA cluster de 2 nodos con base de datos crítica de transacciones.
- **Task:** Failover no controlado durante horario pico — nodo primario se degradó por I/O hang en paths SAN.
- **Action:**
  1. Asumí rol de Incident Commander, abrí bridge call con storage, network y app teams.
  2. Identifiqué causa raíz: firmware bug en FC adapter causaba path timeout → PowerHA interpretó como node failure.
  3. Estabilicé el nodo secundario (verificar RG activo, aplicación respondiendo).
  4. Apliqué workaround: aumentar `hcheck_interval` en PowerHA + actualizar FC microcode.
  5. Coordiné con IBM Support para APAR definitivo.
- **Result:** Downtime total: 8 minutos. RCA entregado en 24h. Cambio implementado en todos los clusters similares como acción preventiva.

### Pregunta 14: "¿Cómo coordinas un Change de upgrade de AIX en producción bancaria?"

```
1. RFC (Request for Change) en ServiceNow
   ├── Categoría: Standard/Normal según riesgo
   ├── Impact Assessment: LPARs afectadas, aplicaciones, SLAs
   ├── Implementation Plan paso a paso
   ├── Rollback Plan con tiempos estimados
   ├── Test Plan post-implementación
   └── Aprobaciones: CAB, App Owner, Security, Infra Manager

2. Pre-Implementation (D-7)
   ├── mksysb de cada LPAR
   ├── alt_disk_install como rollback express
   ├── Validar NIM resources
   └── Dry-run en ambiente de QA si existe

3. Execution Window
   ├── Checklist de go/no-go
   ├── Bridge call abierto con todos los stakeholders
   ├── Ejecución por waves (no todas las LPARs juntas)
   └── Smoke test después de cada wave

4. Post-Implementation
   ├── Monitoreo 48h intensivo
   ├── Validación de SLAs y performance baselines
   ├── Cierre del Change en ServiceNow
   └── Knowledge Article si hubo lessons learned
```

---

## 🟣 BLOQUE 5: Preguntas Trampa y Edge Cases (Rapid-Fire L3)

Estas preguntas las usan los entrevistadores técnicos senior para distinguir a un sysadmin L2 de un arquitecto/L3 que realmente ha rescatado servidores en producción.

### Pregunta 15: "Falla un disco en un mirror de rootvg (hdisk1). Explícame paso a paso cómo reemplazarlo en caliente sin reiniciar el servidor."

**Respuesta estructurada L3:**

```bash
# 1. Romper el mirror del disco dañado
unmirrorvg rootvg hdisk1

# 2. Sacar el disco del Volume Group
reducevg rootvg hdisk1

# 3. Quitar el disco del bootlist del sistema
bootlist -m normal hdisk0

# 4. Remover el dispositivo lógico del ODM
rmdev -dl hdisk1

# 5. Hot-swap del disco físico (usando Task Selection de diag o replace hot-plug)
diag -> Task Selection -> Hot Plug Task -> SCSI/RAID Device Support -> Replace/Remove

# 6. Una vez insertado el nuevo disco físico, redescubrir en AIX
cfgmgr

# 7. Agregar el nuevo disco a rootvg
extendvg rootvg hdisk1

# 8. Re-crear el mirror (en background con -S para no saturar I/O)
mirrorvg -S -c 2 rootvg hdisk1

# 9. Crear el boot image en el nuevo disco (CRÍTICO — sin esto no booteará si hdisk0 falla)
bosboot -ad /dev/hdisk1

# 10. Actualizar el bootlist con ambos discos
bootlist -m normal hdisk0 hdisk1
bootlist -m normal -o   # Verificar que ambos aparecen
```

---

### Pregunta 16: "La LPAR está al 98% de Paging Space y el kernel empezó a mandar SIGDANGER/SIGKILL. ¿Cómo lo resuelves en caliente sin reiniciar?"

**Respuesta estructurada L3:**

> "En AIX, cuando el paging space llega al umbral crítico, el kernel mata procesos. La prioridad absoluta es ganar headroom de swap inmediatamente y estabilizar:
>
> 1. **Ganar headroom de inmediato (extensión en caliente):**
>    ```bash
>    lsps -a                       # Identificar el paging space activo (ej: hd6)
>    chps -s 8 hd6                 # Extender en caliente agregando 8 Logical Partitions (LPs)
>    ```
>    Si rootvg no tiene PPs libres, creo un paging space temporal de emergencia en otro VG:
>    ```bash
>    mkps -a -n -s 16 datavg hdisk5 # Crear y activar swap temporal
>    ```
>
> 2. **Identificar y contener al consumidor:**
>    ```bash
>    ps aux | sort -nrk4 | head -10  # Top consumidores de %MEM / RSS
>    svmon -P -t 5                   # Procesos consumiendo más memory frames
>    ```
>
> 3. **Tuning dinámico de VMM para evitar paging de filesystem cache:**
>    En AIX tradicional, el cache de archivos puede estrangular a la memoria computacional:
>    ```bash
>    vmo -p -o minperm%=5 -o maxclient%=20 -o lru_file_repage=0
>    ```
>    Esto fuerza a AIX a desalojar páginas de cliente (JFS2/NFS cache) antes de enviar memoria de procesos al disco."

---

### Pregunta 17: "Al importar un VG compartido en otra LPAR o en PowerHA, obtienes 'Device busy' o 'Reservation Conflict'. ¿Cuál es la causa raíz y cómo lo solucionas?"

**Respuesta estructurada L3:**

> "Esto ocurre por la **SCSI reserve policy** de los discos en la SAN. Por defecto, AIX puede registrar una reserva exclusiva (SCSI-2 reserve o single-path reserve) en el hdisk. Cuando otra LPAR o nodo intenta acceder a la LUN, el storage array rechaza el I/O.
>
> **Solución:**
> 1. En entornos virtuales o de cluster (dual-VIOS, PowerHA, Oracle RAC), la política de reserva DEBE ser `no_reserve` o `PR_shared` (Persistent Reserve):
>    ```bash
>    # Ver política actual
>    lsattr -El hdiskX | grep reserve_policy
>
>    # Cambiar a no_reserve (requiere que el VG esté variado off si no está en concurrente)
>    chdev -l hdiskX -a reserve_policy=no_reserve
>    ```
> 2. En VIO Server, el disco que se mapea a una LPAR cliente también debe tener `reserve_policy=no_reserve` en ambos VIOS para permitir failover transparente sin bloqueo de paths."

---

### Pregunta 18: "¿Cómo funciona el SEA Failover con Control Channel y qué sucede si la interfaz del Control Channel se interrumpe?"

**Respuesta estructurada L3:**

> "En un ambiente dual-VIOS, el Shared Ethernet Adapter (SEA) se configura en modo failover:
> - **VIOS-1 (Primary):** Maneja todo el tráfico de red de las LPARs.
> - **VIOS-2 (Backup):** Mantiene sus interfaces en standby para evitar bucles de red (bridging loops).
>
> **Control Channel:** Es una VLAN dedicada exclusiva (no ruteable, sin tráfico de producción) que conecta directamente ambos VIOS a través de adapters virtuales dedicados.
> - Su función es transmitir heartbeats constantes (keepalives) entre ambos SEAs.
>
> **¿Qué pasa si el Control Channel se cae?**
> Si el VIOS secundario deja de recibir heartbeats pero su interfaz física externa sigue viva, puede interpretar que el VIOS primario murió y promoverse a PRIMARY. Esto causaría un **Split-Brain de red** (ambos VIOS puenteando el mismo tráfico, generando tormentas de broadcast y MAC flapping en los switches Cisco/Arista de la red).
> - **Mitigación L3:** Monitorear permanentemente el estado de SEA con `entstat -d entX | grep -E "State|High Availability Mode"` y asegurar que el trunking y switch port-channels tengan Spanning Tree (BPDU guard/PortFast) configurado acorde a las mejores prácticas de IBM."

---

### Pregunta 19: "Una LPAR se queda colgada durante el netboot con NIM en código LED (ej: 0611 o timeout en tftp). ¿Cuál es tu secuencia de diagnóstico?"

**Respuesta estructurada L3:**

> "Los códigos LED de boot de red indican exactamente en qué fase del handoff falló el bootp/tftp/NFS:
>
> 1. **Fase BootP / DHCP (LED 0611 o bucle de red):**
>    - La LPAR no está recibiendo su IP o los datos de arranque.
>    - En el NIM Master: revisar `/etc/bootptab` — confirmar que la MAC address de la LPAR cliente y su IP estén registradas.
>    - Confirmar que el daemon de bootp esté activo: `lssrc -s inetd` y `/etc/inetd.conf`.
>
> 2. **Fase TFTP (Transferencia del kernel de boot):**
>    - Si recibe IP pero no descarga el kernel: firewall o ACL bloqueando UDP puerto 69 (TFTP).
>    - Verificar que el archivo del SPOT existe en `/tftpboot/lpar_client`.
>
> 3. **Fase NFS Mount del SPOT (LED 0613 / NFS hang):**
>    - El kernel ya arrancó pero no puede montar el SPOT para continuar la instalación.
>    - En el NIM Master: `showmount -e` — verificar que `/export/nim/spot/...` esté exportado con permisos para la IP de la LPAR.
>    - Verificar servicio NFS: `lssrc -g nfs`."

---

## 🔷 BLOQUE 6: Escenarios Críticos Avanzados (Deep L3 Troubleshooting & Kernel Operations)

### Pregunta 20: "El comando `lsdev` y `lspv` fallan o muestran errores extraños, y sospechas de corrupción en el ODM (Object Data Manager). ¿Cómo lo diagnosticas y reparas?"

**Respuesta estructurada L3:**

> "El ODM es la base de datos relacional interna de AIX donde se almacena toda la configuración de hardware, dispositivos, drivers y software (`/etc/objrepos`, `/etc/security/objrepos`, `/usr/lib/objrepos`). Si el ODM se corrompe (usualmente por cortes de energía durante `cfgmgr` o instalaciones fallidas de `installp`), el sistema pierde la noción de los dispositivos.
>
> **Secuencia de Diagnóstico y Reparación:**
>
> ```bash
> # 1. Verificar variables de entorno del ODM (asegurar que apuntan a los repos oficiales)
> echo $ODMDIR  # Típicamente /etc/objrepos
> 
> # 2. Intentar consultar una clase específica del ODM para aislar el fallo
> odmget PdDv > /dev/null
> # Si arroja error de checksum o lock file, el ODM está corrupto.
> 
> # 3. Verificar locks huérfanos o archivos de bloqueo
> ls -la /etc/objrepos/lck* /etc/objrepos/lock*
> rm -f /etc/objrepos/lck* /etc/objrepos/lock*  # Limpiar locks si la sesión anterior murió
> 
> # 4. Si el ODM de dispositivos (CuDD / CuAt) está dañado, restaurar desde el respaldo automático del sistema
> # AIX guarda respaldos diarios en /usr/lib/methods o /etc/methods o se pueden extraer de mksysb
> 
> # 5. Reconstruir la información de boot y ODM base
> savebase -v  # Actualiza la información de boot con los datos actuales del ODM
> 
> # 6. Si hay corrupción severa en rootvg, arrancar en modo Mantenimiento (SMS / USB / CD / NIM maintenance mode)
> # Montar rootvg en /mnt:
> mount vg00 /mnt
> # Chroot o exportar ODMDIR temporal para correr odmfix / odmcreate
> odmcreate /usr/lib/objrepos/CuDv
> ```
> **Punto L3:** "En producción bancaria, nunca se manipula el ODM a ciegas. Si `savebase` y la limpieza de locks no resuelven, se recurre al último `mksysb` verificado o se utiliza el modo de mantenimiento de NIM."

---

### Pregunta 21: "Un cluster PowerHA sufre un evento de particionamiento de red (Split-Brain potencial). ¿Cómo analiza el motor de cluster qué ocurrió y cómo fuerza la sincronización?"

**Respuesta estructurada L3:**

> "PowerHA SystemMirror utiliza mecanismos estrictos de arbitraje (Heartbeats por red y discos de arbitraje o repositorio) para evitar que dos nodos tomen el control simultáneo del mismo Volume Group compartido (lo que corrompería la base de datos).
>
> **Diagnóstico forense del evento:**
>
> ```bash
> # 1. Revisar el historial de eventos del cluster
> clshowlog /var/hacmp/log/hacmp.out
> 
> # 2. Revisar el log del Cluster Manager en ambos nodos
> cat /var/hacmp/adm/cluster.log | grep -E "ERROR|CRITICAL|NODE_UP|NODE_DOWN|BEAT"
> 
> # 3. Verificar estado actual de los daemons de cluster
> lssrc -g cluster
> 
> # 4. Verificar estado de sincronización de la configuración (Cluster Verification)
> clvercl
> 
> # 5. Si la configuración quedó desincronizada (Configuration Mismatch) tras un failover forzado:
> cl_smitty cluster  # O vía CLI:
> clsyncdata         # Sincroniza la configuración de cluster de un nodo maestro al resto
> 
> # 6. Forzar inicio limpio del cluster si un nodo se quedó colgado en estado 'PENDING':
> clclstr -m ambos -e stop   # Detener cluster en ambos nodos de forma limpia
> clclstr -m nodo01 -e start # Iniciar nodo primario primero y validar STABLE
> clclstr -m nodo02 -e start # Iniciar nodo secundario
> ```"

---

### Pregunta 22: "Tienes procesos colgados en estado `D` (uninterruptible sleep) porque un fileset JFS2 o NFS se colgó por latencia en la SAN o caída del storage. `kill -9` no funciona. ¿Cómo lo manejas?"

**Respuesta estructurada L3:**

> "Los procesos en estado `D` están esperando una respuesta del kernel/driver de I/O o del servidor NFS y **no responden a señales** (ni siquiera kill -9) porque el kernel bloquea la cancelación hasta que el driver responda o devuelva timeout.
>
> **Estrategia de Mitigación L3:**
>
> 1. **Identificar el origen del bloqueo de I/O:**
>    ```bash
>    # Ver procesos colgados y su wait channel (WCHAN)
>    ps -el | grep -E " D "
>    
>    # Verificar si el disco responsable está en estado muerto o con paths perdidos
>    errpt -a | grep -i disk
>    lspv | grep -i missing
>    ```
> 
> 2. **Analizar la salud de los paths SAN / VIO Server:**
>    ```bash
>    # Verificar si los adaptadores Fibre Channel sufrieron link down
>    lsattr -El fcs0
>    fcstat fcs0
>    ```
> 
> 3. **Si es un Filesystem NFS colgado (Network File System):**
>    - Si el filesystem fue montado con la opción `hard` (por defecto en AIX para seguridad de datos), el cliente reintentará indefinidamente hasta que el servidor NFS responda.
>    - Para desmontar a la fuerza (después de aislar el problema de red/servidor):
>      ```bash
>      umount -f /mnt/punto_montaje  # Force unmount
>      ```
> 
> 4. **Si es un disco JFS2 / LVM local o SAN colgado:**
>    - Si el path de MPIO se recupera (`chpath`), el kernel liberará los procesos en `D` automáticamente.
>    - Si el almacenamiento está totalmente irrecuperable y el proceso bloquea un apagado limpio, el último recurso en ventana de mantenimiento es un reinicio controlado del sistema operativo (`shutdown -Fr`). En banca, esto requiere aprobación de Change Management."

---

### Pregunta 23: "Administras un entorno con NPIV (N-Port ID Virtualization) en VIO Servers. Una LPAR cliente perdió conectividad a sus LUNs SAN. ¿Cómo diagnosticas el mapeo NPIV desde el VIOS y la LPAR?"

**Respuesta estructurada L3:**

> "NPIV virtualiza el puerto físico Fibre Channel (FC HBA) asignando WWPNs virtuales (vwwn) directamente a la LPAR cliente, permitiendo zoning dedicado en el SAN switch sin pasar por emulación SCSI del VIOS.
>
> **Flujo de Diagnóstico NPIV (VIOS ➔ LPAR):**
>
> ```bash
> # --- EN EL VIO SERVER ---
> # 1. Verificar el estado de los adaptadores físicos FC (fcs)
> lsdev -type adapter | grep fcs
> 
> # 2. Listar los mapeos NPIV activos y verificar el WWPN virtual y el estado del puerto físico (Fabric Status)
> lsmap -all -npiv
> # Salida esperada: VFCNAME CLIENT    PHYSLUN   VTD     STATUS
> #                   fcs2     lpar01    ...      ...     ACTIVE
> 
> # 3. Verificar si el puerto físico del VIOS ve el fabric switch
> fcstat fcs0 | grep -i "Port Status"
> 
> # --- EN LA LPAR CLIENTE ---
> # 4. Verificar los adaptadores virtuales FC en la LPAR
> lsdev -Cc adapter | grep fcs
> 
> # 5. Verificar los WWPNs virtuales asignados a la LPAR (visibles también en la HMC profile)
> lscfg -vl fcs0
> 
> # 6. Forzar redescubrimiento del HBA virtual en la LPAR
> cfgmgr -vl fcs0
> 
> # 7. Verificar si los discos SAN aparecen y sus paths MPIO están habilitados
> lspath
> ```
> **Si el Zoning cambió en el SAN switch:** El equipo de storage debe re-validar que los WWPNs virtuales de la LPAR sigan en la zone set correcta."

---

### Pregunta 24: "Una instancia de base de datos Enterprise (Oracle/DB2) en AIX experimenta thrashing de memoria y degradación severa. ¿Cómo utilizas `svmon` para diagnosticar el uso real de memoria (computacional vs fileset cache) y qué parámetros de VMM ajustas?"

**Respuesta estructurada L3:**

> "AIX maneja la memoria virtual mediante el VMM (Virtual Memory Manager), dividiéndola en tres categorías: **Computational memory** (procesos, heaps, shared memory de DB), **Permanent memory** (filesystems JFS2 cacheados), y **Client memory** (NFS / JFS2 remotos o JFS2 comprimidos).
>
> **Diagnóstico Avanzado con `svmon`:**
>
> ```bash
> # 1. Análisis global del uso de memoria en marcos de 4KB (o 64KB/16MB si usa Huge/Large Pages)
> svmon -G
> # Output muestra: memory size, inuse, pin, free, virtual, available
> 
> # 2. Analizar qué procesos están acaparando memoria computacional vs cache
> svmon -P -t 15  # Top 15 procesos ordenados por consumo de memoria real
> 
> # 3. Analizar uso de memoria por segmento (identificar memory leaks en aplicaciones o shared memory excesiva)
> svmon -S -u
> 
> # --- ACCIÓN DE TUNING CON VMM (vmo) ---
> # Si el sistema hace paging excesivo porque el kernel prioriza cache de archivos sobre la memoria de la Base de Datos:
> 
> # Ver valores actuales de VMM:
> vmo -a | grep -E "minperm|maxperm|maxclient|lru_file_repage"
> 
> # Ajustar permanentemente (con flag -p) para proteger la memoria computacional de Oracle/DB2:
> vmo -p -o minperm%=5 -o maxperm%=20 -o maxclient%=20
> 
> # Forzar limpieza de páginas de archivo inútiles:
> vmo -o lru_file_repage=0
> 
> # Habilitar Large Pages para bases de datos transaccionales (reduce el overhead de TLB misses):
> vmo -o lgpg_regions=256 -o lgpg_size=16777216  # 256 regiones de 16MB = 4GB de Large Pages dedicadas
> ```
> **Punto L3 para la entrevista:** "En bases de datos transaccionales de alto rendimiento en AIX, el ajuste del VMM (`minperm`/`maxperm`) y el uso de Large Pages eviten que el sistema operativo entre en *paging thrashing* durante picos de procesamiento batch."

---

### Lo que Infosys busca (leído entre líneas del JD):

1. **Alguien que pueda liderar la migración PowerPath→MPIO de FY2027.** Este es el proyecto estrella. Si demuestras que lo has hecho, estás dentro.
2. **Experiencia con VIOS 3→4 upgrades.** Power10 + VIOS 4.x es su roadmap.
3. **NIM a escala.** 50+ LPARs, no 3.
4. **Comunicación.** Pueden explicar el riesgo técnico a stakeholders no técnicos.
5. **ServiceNow.** Incident, Change, Problem — vocabulario ITIL.

### Red Flags que evitar:
- ❌ No decir "solo he usado SmitTY" — demuestra que sabes la línea de comandos
- ❌ No confundir PowerPath (EMC) con PowerHA (clustering)
- ❌ No decir que harías el upgrade de todos los VIOS al mismo tiempo
- ❌ No olvidar mencionar el rollback plan — en banca es obligatorio

### Vocabulario clave para sonar L3:
- "Rolling upgrade" (nunca ambos VIOS juntos)
- "Implementation plan con rollback documentado"
- "Risk assessment y impact analysis"
- "Coordinar bridge call con IBM Support"
- "CAB approval y change freeze calendar"
- "Post-implementation review"
- "RCA con 5-Whys o Ishikawa"

---

*Preparado para posición L3 AIX/Linux — Infosys 155580BR*
*Última actualización: Noviembre 2026*
