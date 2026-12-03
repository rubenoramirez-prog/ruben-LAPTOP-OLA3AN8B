# Checklist de Última Hora — Entrevista L3 AIX/Linux (Infosys)

> **Fecha:** Hoy
> **Posición:** L3 AIX/Linux Administrator (Ref: 155580BR)
> **Objetivo:** Repasar en 20-30 minutos lo esencial para dominar la llamada.

---

## 🎯 1. Tu Elevator Pitch (Los primeros 2 minutos)
*Cuando te presten el micrófono para presentarte, di exactamente esto:*

> "Tengo 5-7 años de experiencia administrando infraestructura AIX y Linux de misión crítica en el sector financiero mexicano. Trabajé con AIX 5.3 hasta 7.2 sobre hardware IBM Power5 a Power8. Mi experiencia cubre el stack completo: virtualización con HMC y VIOS, alta disponibilidad con PowerHA SystemMirror, y automatización con NIM. Hoy en día mi foco técnico es RHEL, Terraform, Ansible y cloud, pero la mentalidad de ingeniería L3 que traigo es la misma: planificación rigurosa, gestión de cambios ITIL, planes de rollback documentados y cero sorpresas en producción. Este rol en Infosys me atrae precisamente porque combina esa solidez en AIX — especialmente con los retos de migración y modernización que tienen por delante — con la automatización moderna."

---

## 🛠️ 2. Los 3 Pilares que DEBES Domiar (Van a preguntar sobre esto)

### 🔴 Pilar A: Migración de PowerPath a MPIO
- **¿Qué es?** Mover el control de paths SAN del driver propietario de EMC (PowerPath) al PCM nativo de AIX.
- **Flujo mental de respuesta:**
  1. **Discovery:** Inventario con `powermt display dev=all`, mapeo de WWNs, VGs y dependencias de apps.
  2. **Preparación:** Filesets de PCM (`devices.fcp.disk.*`), mksysb y alt_disk de respaldo.
  3. **Ejecución (Una LPAR a la vez):** Detener apps -> Desmontar files -> Variar off / exportar VG -> `emcpadm deinstall` -> `cfgmgr` -> Verificar `lspath` -> `importvg -y vgname hdiskX` (usando PVID, no nombre de disco).
  4. **Validación:** Monitorear `errpt` y `iostat` 48 horas.

### 🟡 Pilar B: VIOS Upgrades (3.x ➔ 4.x)
- **Regla de oro:** **Rolling upgrade (nunca ambos VIOS al mismo tiempo).**
- **Flujo mental de respuesta:**
  1. Validar compatibilidad de firmware del Power System.
  2. Tomar snapshot de mappings con `lsmap -all -npiv` y respaldar con `backupios`.
  3. Actualizar VIOS secundario (mientras el primario absorbe el tráfico).
  4. Verificar `ioslevel` y reconexión de paths en LPARs clientes.
  5. Esperar 24h de estabilidad y repetir con el VIOS primario.

### 🟢 Pilar C: NIM (Network Installation Manager)
- **¿Para qué sirve?** Provisioning y patching masivo (ej: 50+ LPARs).
- **Conceptos clave:** `lpp_source` (repositorio), `SPOT` (boot image), `nim -o cust` (patching remoto), `installp -C` (cleanup de instalaciones parciales).
- **Estrategia:** Trabajar en **waves** (olas de menor a mayor criticidad), nunca un *Big Bang*.

---

## 🚨 3. Las 5 Reglas de Oro para Responder en el Panel

1. **Estructura STAR para incidentes:** Situación, Tarea, Acción, Resultado. (Ej: Failover no planificado de PowerHA por path timeout en SAN).
2. **El Rollback es obligatorio en banca:** Siempre menciona que tomaste `mksysb`, `alt_disk_install` o `backupios` antes de tocar producción. Un L3 sin plan de rollback es una red flag para el cliente bancario.
3. **Usa vocabulario ITIL / ServiceNow:** Habla de RFC (Request for Change), CAB approval, Impact Assessment, Major Incident, RCA (Root Cause Analysis), SLA.
4. **No memorices sintaxis exacta, explica la lógica:** Si te trabas con un comando, di: *"El comando exacto lo consultaría en la documentación de IBM, pero la lógica técnica es..."*
5. **Comunícate como líder:** Muestra que no solo ejecutas, sino que coordinas con equipos de Storage, Redes, Application Owners e IBM Support en *bridge calls*.

---

## ⚡ 3.5. Preguntas Trampa / Quick-Fire L3 (Reflejo Inmediato)
*Preguntas que un Lead Architect de Infosys lanza para medir instinto de producción:*

1. **"¿Cómo reemplazas un disco en mirror de rootvg en caliente?"**
   - **Reflejo:** `unmirrorvg rootvg hdisk1` $\rightarrow$ `reducevg rootvg hdisk1` $\rightarrow$ `rmdev -dl hdisk1` $\rightarrow$ Hot-swap físico $\rightarrow$ `cfgmgr` $\rightarrow$ `extendvg rootvg hdisk1` $\rightarrow$ `mirrorvg -S -c 2 rootvg hdisk1` $\rightarrow$ **`bosboot -ad /dev/hdisk1`** $\rightarrow$ `bootlist -m normal hdisk0 hdisk1`. *(El `bosboot` es la palabra mágica que esperan escuchar).*

2. **"¿Paging space al 95% y matando procesos (SIGDANGER)?"**
   - **Reflejo:** Ganar espacio en caliente: `chps -s 8 hd6` (o `mkps` en otro VG). Ajustar VMM para frenar cache de archivos: `vmo -p -o minperm%=5 -o maxclient%=20 -o lru_file_repage=0`.

3. **"¿Device busy o Reservation conflict al importar un VG?"**
   - **Reflejo:** SCSI reserve policy del storage. Cambiar en ambos paths/VIOS: `chdev -l hdiskX -a reserve_policy=no_reserve`.

4. **"¿Qué pasa si el Control Channel de un SEA failover se cae?"**
   - **Reflejo:** Riesgo de Split-Brain de red. Sin heartbeats, el VIOS backup cree que el primario murió y se activa, causando broadcast storm y MAC flapping en los switches.

5. **"¿Netboot de NIM colgado en código LED / TFTP timeout?"**
   - **Reflejo:** Verificar `/etc/bootptab` en NIM master, daemon `bootpd`/`tftpd` activo, firewall UDP 69 y permisos NFS del SPOT en `showmount -e`.

---

## ⏱️ 4. Cheat Sheet de Comandos Relámpago

```bash
# Estado y Hardware
oslevel -s                  # Nivel exacto de AIX
errpt -a | head -50         # Errores recientes

# Storage y MPIO
lspv                        # Discos físicos y PVIDs
lspath -l hdisk0            # Verificar paths MPIO
powermt display dev=all     # Inventario PowerPath

# VIOS
ioslevel                    # Versión de VIOS
lsmap -all                  # Mappings virtuales SCSI / NPIV

# Clustering
clRGinfo                    # Estado de Resource Groups (PowerHA)
lssrc -ls clstrmgrES        # Estado del cluster

# NIM
lsnim -l client_name        # Estado de cliente NIM
nim -o cust                 # Push de updates/fixes
```

---
**¡Mucho éxito en la entrevista de hoy! Tienes la experiencia, el conocimiento y las herramientas estructuradas para clavarla.** 🚀
