# Simulacro de Entrevista Técnica L3 AIX/Linux — Infosys

> **Formato:** Entrevista técnica de 60 minutos con panel de 2-3 entrevistadores.
> **Estilo Infosys:** Directo, con follow-ups tipo "¿y si eso falla?", buscan profundidad L3.
> **Tip general:** Si no recuerdas un comando exacto, describe el flujo lógico y di
> "la sintaxis exacta la verificaría en la documentación, pero el approach es..."
> Eso es válido a nivel L3 — lo que importa es el criterio, no memorizar flags.

---

## RONDA 1 — Calentamiento (5 min)

### P1: "Cuéntame sobre tu experiencia con AIX. ¿Qué versiones, qué tipo de ambientes?"

**✅ Respuesta modelo:**

> "Tengo 5-7 años de experiencia administrando AIX en ambientes de producción del sector
> financiero mexicano. Trabajé con AIX 5.3, 6.1, 7.1 y 7.2 sobre hardware IBM Power5
> hasta Power8.
>
> Mi scope cubría el stack completo: desde la capa de virtualización — administración de
> LPARs via HMC, configuración de VIO Servers para I/O virtualizado — hasta la capa de
> alta disponibilidad con PowerHA SystemMirror, incluyendo diseño de Resource Groups y
> ejecución de failovers planificados.
>
> En el día a día, mis responsabilidades principales eran performance tuning usando nmon
> y topas, gestión de storage SAN con multipathing, y provisioning de LPARs nuevas usando
> NIM para builds estandarizados.
>
> Actualmente mi foco es infraestructura Linux — RHEL, Terraform, Ansible — pero la
> mentalidad de enterprise L3 que desarrollé en AIX es exactamente la misma: planificación
> rigurosa, rollback documentado, cero sorpresas en producción."

**💡 Por qué esta respuesta funciona:**
- Nombra versiones y hardware concretos (no genérico)
- Cubre las 4 áreas del JD (LPAR, VIO, PowerHA, Performance)
- Reconoce honestamente la transición a Linux sin disculparse
- Conecta la experiencia AIX con el rol actual

---

## RONDA 2 — PowerPath a MPIO (15 min) 🔴

### P2: "Tenemos un proyecto de migración de PowerPath v7 a MPIO nativo en AIX 7.2. ¿Cómo lo abordarías?"

**✅ Respuesta modelo:**

> "Lo primero es entender que PowerPath es el driver de multipathing propietario de
> EMC/Dell, y MPIO es el subsistema nativo de AIX. La migración implica cambiar quién
> controla los paths a las LUNs SAN — del driver EMC al PCM nativo de AIX.
>
> Yo lo estructuraría en 4 fases:
>
> **Fase 1 — Discovery.** Antes de tocar nada, necesito un inventario completo. Ejecutaría
> `powermt display dev=all` en cada LPAR para listar todas las LUNs bajo PowerPath, qué
> hdisks tienen, cuántos paths, qué política de balanceo usan. También necesito saber qué
> Volume Groups están sobre esos discos y qué aplicaciones los usan. Este mapeo es crítico
> porque después de la migración los hdisks pueden renumerarse.
>
> **Fase 2 — Preparación.** Verifico que el nivel de AIX (TL y SP) es compatible con el
> PCM nativo o con SDDPCM si el storage es IBM. Instalo los filesets necesarios:
> `devices.fcp.disk.*` para MPIO genérico, o `devices.sddpcm.*` si es storage IBM.
> Tomo mksysb de respaldo de cada LPAR. Si es posible, hago alt_disk_install para tener
> un rootvg alternativo como rollback express.
>
> **Fase 3 — Ejecución.** Siempre una LPAR a la vez, nunca masivo. El flujo es:
> 1. Detengo aplicaciones y desmonto filesystems
> 2. Exporto o varío off los Volume Groups: `varyoffvg datavg` y `exportvg datavg`
> 3. Desinstalo PowerPath: `emcpadm deinstall` — esto remueve el driver
> 4. Ejecuto `cfgmgr` para que AIX redescubra los discos en modo MPIO nativo
> 5. Verifico paths: `lspath` — cada disco debe mostrar al menos 2 paths Enabled
> 6. Re-importo los VGs. Aquí es clave usar el PVID, no el nombre del hdisk, porque el
>    numbering puede cambiar: `importvg -y datavg hdiskNuevo`
> 7. Monto filesystems, levanto aplicaciones
> 8. Verifico I/O con `iostat` y monitoreo `errpt` por anomalías
>
> **Fase 4 — Validación.** Monitoreo intensivo 48-72 horas. Verifico que no haya path
> flapping en errpt, que las políticas de balanceo estén correctas, y que el performance
> sea comparable al baseline pre-migración."

---

### P2-Follow-Up A: "¿Qué pasa si después de correr cfgmgr los discos no aparecen?"

**✅ Respuesta modelo:**

> "Ese es el escenario más común de troubleshooting en esta migración. Iría paso por paso:
>
> 1. **¿Los filesets de PCM están instalados?**
>    `lslpp -l devices.fcp.disk.* devices.sddpcm.*`
>    Si faltan, no hay driver para presentar los discos.
>
> 2. **¿El FC adapter tiene sesión con el storage?**
>    `fcstat fcs0` — busco 'Attention Type' y 'FC Login Status'. Si no hay login, el
>    problema es de zoning o de fibra física, y ahí escalo a storage/SAN team.
>
> 3. **¿Quedaron entradas huérfanas de PowerPath en el ODM?**
>    `lsdev -Cc disk` — si veo discos en estado 'Defined' (no Available), es que el
>    ODM tiene definiciones fantasma. Los limpio con `rmdev -dl hdiskX` y vuelvo a
>    correr `cfgmgr`.
>
> 4. **¿El storage tiene ALUA habilitado?**
>    Algunos arrays EMC requieren que se configure Active/Optimized vs Active/Non-Optimized
>    paths. Si MPIO no sabe interpretar eso, puede ignorar los paths. Verifico con el
>    storage team y ajusto los atributos del PCM.
>
> 5. **Último recurso:** Fuerzo el descubrimiento en el adapter específico:
>    `cfgmgr -vl fcs0` — el flag `-v` me da verbose output para ver exactamente dónde
>    falla el discovery."

---

### P2-Follow-Up B: "¿Cómo manejas el cambio de hdisk numbering después de la migración?"

**✅ Respuesta modelo:**

> "Este es un riesgo real y hay que prepararse antes de la migración, no después.
>
> **Antes de migrar**, documento el mapeo completo:
> - PVID de cada disco: `lspv` — el PVID no cambia aunque cambie el hdisk number
> - WWN de la LUN: desde PowerPath `powermt display dev=all` me da el WWN
> - Qué VG pertenece a cada disco: `lspv` muestra el VG assignment
>
> **Después de migrar**, cuando cfgmgr crea los discos nuevos, los identifico por PVID:
> ```
> lspv
> # hdisk5    00f6b3d2a7e12345    datavg    active
> ```
>
> Para re-importar el VG, no uso el nombre del hdisk directamente — uso el PVID como
> referencia:
> ```
> importvg -y datavg hdisk5
> ```
>
> Si tengo aplicaciones o scripts que hacen referencia a hdisks por nombre (ej: paths
> en archivos de config de Oracle, DB2, o middleware), necesito un audit previo para
> identificar esas dependencias y actualizarlas post-migración.
>
> **Tip práctico:** Creo un script de pre-migración que genera un mapeo completo
> hdisk→PVID→VG→mount_point y lo guardo fuera del servidor. Eso me salva si algo
> sale mal."

---

### P2-Follow-Up C: "¿Cuál es la diferencia entre SDDPCM y el PCM nativo de AIX?"

**✅ Respuesta modelo:**

> "SDDPCM es el Path Control Module que IBM distribuye como fileset separado,
> específicamente para storage IBM — DS8000, SVC, FlashSystem. Se instala con
> `devices.sddpcm.*` y tiene su propio set de comandos de diagnóstico como
> `pcmpath query device` y `pcmpath query adapter`.
>
> El PCM nativo viene incluido en el AIX base. Es genérico y funciona con cualquier
> storage que tenga ODM rules — EMC, NetApp, HDS, HPE, etc. Se administra con los
> comandos estándar de AIX: `lspath`, `lsattr`, `chpath`.
>
> La dirección estratégica de IBM desde AIX 7.2 TL5 en adelante es migrar hacia el
> PCM nativo y deprecar SDDPCM gradualmente. Para este proyecto de migración desde
> PowerPath, si el storage destino es EMC/Dell, el PCM nativo es la opción correcta.
> Si es storage IBM, tengo la opción de usar SDDPCM o PCM nativo, pero IBM recomienda
> el nativo para nuevas implementaciones.
>
> En la práctica, la diferencia operativa principal es el tooling: con SDDPCM uso
> `pcmpath` para diagnósticos, con PCM nativo uso `lspath` y `lsattr`. El comportamiento
> de multipathing — failover, round-robin, load balancing — es comparable en ambos."

---

## RONDA 3 — VIOS (15 min) 🟡

### P3: "Necesitamos hacer upgrade de VIOS 3.1 a VIOS 4.1. ¿Cómo lo planificas?"

**✅ Respuesta modelo:**

> "Lo primero que valido es que estamos en una configuración de dual-VIOS — es decir,
> cada LPAR cliente tiene redundancia de I/O a través de dos VIO Servers. Si alguna LPAR
> depende de un solo VIOS, esa es una conversación que hay que tener antes de tocar nada.
>
> **Pre-requisitos que verifico:**
>
> 1. **Compatibilidad de firmware.** VIOS 4.x requiere un nivel mínimo de firmware del
>    Power System. Verifico con `lsmcode -c` en la HMC y consulto la matriz de
>    compatibilidad de IBM. Si el firmware no es compatible, primero hay que actualizarlo
>    — y eso es otro change con su propia ventana.
>
> 2. **Estado actual de los VIOS.** En cada VIOS ejecuto:
>    - `ioslevel` — versión actual
>    - `lsmap -all -npiv` — todos los mappings de NPIV (fiber channel virtual)
>    - `lsmap -all` — todos los mappings de Virtual SCSI
>    - `lsdev -virtual` — dispositivos virtuales
>    - `entstat -d entX` — estado del SEA (Shared Ethernet Adapter), cuál es primary,
>      cuál backup
>
>    Todo esto lo redirijo a archivos y lo guardo en un NFS externo. Este snapshot es
>    mi seguro de vida — si algo sale mal, puedo reconstruir todos los mappings.
>
> 3. **Backup.** Ejecuto `backupios` de cada VIOS a NFS.
>
> **Ejecución — Método Rolling (uno a la vez, NUNCA los dos juntos):**
>
> Empiezo por el VIOS secundario (el que NO tiene las SEAs en modo Primary):
>
> 1. Verifico que todas las LPARs clientes están usando paths del VIOS primario:
>    En cada LPAR: `lspath -l hdiskX` — los paths del VIOS que voy a actualizar deben
>    poder caerse sin impacto.
>
> 2. Ejecuto el upgrade. Puede ser via:
>    - `updateios -accept -install -dev /mnt/nfs/VIOS4_image/` desde el propio VIOS
>    - O desde HMC: Systems Management → Update VIO Server
>
> 3. El VIOS reboota. Post-reboot verifico:
>    - `ioslevel` — debe reflejar la versión 4.1
>    - `lsmap -all` — los mappings deben estar intactos
>    - En cada LPAR cliente: `lspath` — los paths por el VIOS actualizado deben
>      reaparecer como Enabled
>
> 4. Monitoreo 24-48 horas. Si todo OK, repito con el VIOS primario.
>
> **Punto clave:** Entre el upgrade del VIOS-1 y el VIOS-2, dejo al menos 24 horas
> de monitoreo. En banca, si hago los dos el mismo día y algo falla en el segundo,
> me quedo sin redundancia."

---

### P3-Follow-Up A: "Después del upgrade, las LPARs cliente no ven los discos del VIOS actualizado. ¿Qué haces?"

**✅ Respuesta modelo:**

> "Lo abordo en capas, desde el VIOS hacia la LPAR:
>
> **Capa 1 — ¿El VIOS tiene los virtual adapters activos?**
> En el VIOS:
> ```
> lsdev -type adapter | grep vhost
> ```
> Los vhost adapters deben estar en estado Available. Si están Defined, los activo
> con `mkdev -l vhostX`.
>
> **Capa 2 — ¿Los mappings existen?**
> ```
> lsmap -vadapter vhost0 -fmt ":"
> ```
> Si el output está vacío, los mappings se perdieron durante el upgrade. Aquí es donde
> el snapshot que tomé antes me salva. Recreo los mappings:
> ```
> mkvdev -vdev hdisk10 -vadapter vhost0 -dev vtscsi_lpar01_db
> ```
>
> **Capa 3 — ¿La LPAR cliente ve los adapters virtuales?**
> En la LPAR:
> ```
> lsdev -Cc adapter | grep vscsi
> ```
> Si el vscsi adapter está ahí pero los discos no, forzo redescubrimiento:
> ```
> cfgmgr -vl vscsi0
> ```
>
> **Capa 4 — ¿Los discos aparecen pero en estado Defined?**
> ```
> rmdev -l hdiskX
> cfgmgr
> ```
> Esto limpia la definición y la recrea limpia.
>
> **Capa 5 — Si nada funciona**, verifico que no sea un problema de LPAR profile.
> En la HMC, reviso que los virtual slots del profile de la LPAR siguen mapeados
> a los virtual slots del VIOS actualizado. Un upgrade de VIOS no debería cambiar
> esto, pero lo verifico por eliminación."

---

### P3-Follow-Up B: "¿Qué diferencias hay entre VIOS 3 y VIOS 4 que debemos considerar?"

**✅ Respuesta modelo:**

> "Las diferencias clave que impactan la operación son:
>
> 1. **Requisito de hardware:** VIOS 4.x requiere Power9 o superior. Si tenemos
>    hardware Power8 o anterior, no podemos ir a VIOS 4 — nos quedamos en VIOS 3.x
>    con los últimos fix packs.
>
> 2. **Nuevo installer:** VIOS 4.x usa un proceso de actualización diferente. El
>    `updateios` sigue funcionando pero el formato de los medios de instalación cambió.
>    Hay que descargar los ISOs correctos del portal de IBM.
>
> 3. **Live Partition Mobility mejorada:** VIOS 4 tiene mejor soporte para migración
>    de LPARs en caliente entre Power Systems. Si este cliente planea consolidación
>    de hardware, esto es una ventaja.
>
> 4. **Soporte de AIX clients:** VIOS 4.x es compatible con clientes AIX 7.1 TL5+,
>    7.2, 7.3 y Linux. Pero si tenemos alguna LPAR con AIX 6.1 (legacy), hay que
>    verificar compatibilidad.
>
> 5. **Comandos de administración:** La mayoría son iguales (`lsmap`, `mkvdev`, `cfgdev`),
>    pero hay nuevos subcomandos y opciones. El día a día operativo no cambia radicalmente.
>
> La recomendación es revisar la release notes de VIOS 4.1 de IBM y hacer un gap analysis
> contra nuestra configuración actual antes de ejecutar. No asumir compatibilidad."

---

## RONDA 4 — NIM (10 min) 🟢

### P4: "Tenemos 50 LPARs en AIX 7.1 que necesitan subir a 7.2 TL5. ¿Cómo lo haces con NIM?"

**✅ Respuesta modelo:**

> "Para una migración masiva como esta, NIM es la herramienta correcta. El approach es:
>
> **Setup de recursos NIM:**
>
> En el NIM master, creo los recursos necesarios:
>
> 1. **lpp_source** — es el repositorio con todos los filesets de AIX 7.2 TL5. Lo creo
>    desde el DVD/ISO de AIX:
>    ```
>    nim -o define -t lpp_source -a source=/mnt/iso_aix72 \
>        -a server=master -a location=/nim/lpp/aix72tl5 lpp_aix72tl5
>    ```
>
> 2. **SPOT** (Shared Product Object Tree) — es la imagen de boot que los clientes
>    usan para arrancar por red. Se crea a partir del lpp_source:
>    ```
>    nim -o define -t spot -a source=lpp_aix72tl5 \
>        -a server=master -a location=/nim/spot/aix72tl5 spot_aix72tl5
>    ```
>
> 3. **Definir los 50 clientes en NIM** (si no están ya):
>    ```
>    nim -o define -t standalone -a platform=chrp \
>        -a if1='find_net ent0 0' -a netboot_kernel=64 lpar_prod_01
>    ```
>
> **Estrategia de ejecución — Waves, no Big Bang:**
>
> Nunca las 50 de golpe. Las divido en waves:
> - Wave 1: 2-3 LPARs de menor criticidad (QA, desarrollo) — valido el proceso
> - Wave 2-3: LPARs de producción no críticas — 5-8 por wave
> - Wave 4+: LPARs críticas — con ventana de mantenimiento aprobada
>
> Para cada LPAR, el upgrade es un `cust` (customization) de NIM:
> ```
> nim -o cust -a lpp_source=lpp_aix72tl5 \
>     -a installp_flags='-acgXY' -a fixes=update_all lpar_prod_01
> ```
>
> Los flags `-acgXY` significan:
> - `-a` apply
> - `-c` commit (no dejar en estado applied — queremos permanente)
> - `-g` auto-install requisitos
> - `-X` extend filesystem si se necesita espacio
> - `-Y` accept license
>
> **Antes de cada wave:** mksysb + alt_disk como rollback.
> **Después de cada LPAR:** `oslevel -s` para confirmar el nivel, smoke test de la aplicación.
>
> Para automatizar, uso un script ksh que itera sobre una lista de hostnames, hace
> el NIM push, y loguea resultados. Eso me permite ejecutar una wave entera con un
> solo comando y tener audit trail."

---

### P4-Follow-Up A: "Un NIM push falla a mitad del proceso en una LPAR. ¿Cómo la recuperas?"

**✅ Respuesta modelo:**

> "Depende de en qué punto falló:
>
> **Si falló durante la descarga/instalación de filesets (el sistema sigue UP):**
>
> En la LPAR afectada:
> 1. Limpio instalaciones parciales: `installp -C` — esto hace cleanup de cualquier
>    fileset que quedó a medias (estado APPLYING o BROKEN)
> 2. Verifico el nivel actual: `oslevel -s` — probablemente quedó en un nivel intermedio
> 3. Reviso logs: `/var/adm/ras/installp.log` para ver qué fileset específico falló
>    y por qué (falta espacio, dependencia, conflicto)
> 4. Resuelvo la causa (extensión de filesystem, instalación de prerequisito)
> 5. Re-ejecuto el NIM push
>
> **Antes de re-intentar, debo resetear el estado NIM del cliente en el NIM master:**
> ```
> nim -Fo reset lpar_prod_01
> nim -Fo deallocate -a subclass=all lpar_prod_01
> ```
> Esto libera los recursos asignados y deja el cliente en estado `ready for a NIM operation`.
>
> **Si falló durante el reboot post-upgrade (el sistema no arranca):**
>
> Aquí es donde el alt_disk_install me salva:
> 1. Desde HMC, activo la LPAR en modo SMS (boot menu)
> 2. Selecciono el disco alternativo como boot device
> 3. Boot del sistema — vuelvo al AIX 7.1 original
> 4. Investigo qué salió mal, corrijo, re-intento
>
> Si no tengo alt_disk, uso el mksysb via NIM para restaurar:
> ```
> nim -o bos_inst -a source=mksysb -a mksysb=mksysb_lpar01 \
>     -a spot=spot_aix72tl5 lpar_prod_01
> ```
>
> **La lección:** El tiempo invertido en preparar alt_disk ANTES del upgrade se paga
> solo cuando algo falla. En un proyecto de 50 LPARs, algo va a fallar — es estadística."

---

### P4-Follow-Up B: "¿Cuál es la diferencia entre `nim -o cust`, `nim -o bos_inst` y `alt_disk_install`?"

**✅ Respuesta modelo:**

> | Operación | Qué hace | Cuándo la uso | Riesgo |
> |-----------|----------|---------------|--------|
> | `nim -o cust` | Push de updates a un sistema en ejecución (como un remote `installp`) | Patching, upgrade de TL/SP sin reinstalar | Bajo — el sistema sigue corriendo |
> | `nim -o bos_inst` | Instalación completa del OS vía red (reinstall o restore de mksysb) | Build de LPARs nuevas, restore de desastres | Alto — formatea y reinstala |
> | `alt_disk_install` | Clona rootvg a un disco alternativo y aplica updates ahí | Upgrade de OS con rollback instantáneo | Muy bajo — el sistema original no se toca |
>
> Para el proyecto de upgrade 7.1→7.2 de 50 LPARs, mi approach preferido sería:
>
> 1. **alt_disk_install** para las LPARs críticas — instalo AIX 7.2 en el disco alterno,
>    rebooteo desde ahí, y si algo falla, cambio el boot disk y estoy de vuelta en 7.1
>    en minutos
> 2. **nim -o cust** para las LPARs menos críticas donde puedo tolerar un poco más de
>    riesgo y quiero velocidad de ejecución
> 3. **nim -o bos_inst con mksysb** solo como disaster recovery — si una LPAR queda
>    irrecuperable
>
> El `alt_disk_install` con fuente NIM sería:
> ```
> alt_disk_install -d hdisk1 -C -a /etc/objrepos \
>     -l lpp_aix72tl5 -i installp_flags='-acgXY'
> ```
> Donde hdisk1 es el disco alternativo donde se clona y upgradea."

---

## RONDA 5 — PowerHA / Clustering (10 min) 🟠

### P5: "Describe cómo troubleshootearías un failover no planificado de PowerHA."

**✅ Respuesta modelo:**

> "Un failover no planificado es un P1-Sev1 en banca. Mi flujo de respuesta es:
>
> **Minutos 0-5 — Estabilizar:**
>
> 1. ¿La aplicación está respondiendo en el nodo que tomó el Resource Group?
>    - `clRGinfo` — me dice en qué nodo está cada RG y su estado
>    - Si el RG está ONLINE en el standby, la aplicación debería estar corriendo
>    - Verificar con el equipo de aplicaciones que el servicio responde
>
> 2. ¿El nodo original está completamente caído o solo tuvo un evento?
>    - Intentar conectar por SSH/console
>    - Si está up, revisar `errpt -a | head -60` inmediatamente
>
> **Minutos 5-15 — Diagnosticar:**
>
> 3. ¿Por qué PowerHA disparó el failover?
>    ```
>    # En el nodo sobreviviente:
>    lssrc -ls clstrmgrES
>    # Revisar cluster log:
>    /var/hacmp/adm/cluster.log
>    # Eventos del cluster:
>    clshowlog /var/hacmp/log/hacmp.out
>    ```
>
> 4. Causas más comunes que he visto:
>    - **Network heartbeat loss:** Interfaz de red del nodo primario tuvo un flap.
>      Verifico con `entstat -d entX` y logs de switch
>    - **I/O hang:** Un path SAN se colgó y los health checks de PowerHA lo
>      interpretaron como fallo de nodo. Verifico con `errpt | grep -i fcs`
>    - **Kernel panic / crash:** Verifico si hay dump en `/var/adm/ras/`.
>      Si hubo crash, `snap -r && snap -gc` para IBM
>    - **Resource monitor failure:** Un monitor customizado (app-level) reportó
>      fallo. Verifico la configuración del Application Monitor
>
> **Minutos 15-30 — Plan de acción:**
>
> 5. Si el nodo original está estable y la causa fue transitoria:
>    - NO hago fallback automático inmediatamente
>    - Primero valido que el nodo original está sano
>    - Coordino con app team un fallback planificado en ventana controlada
>
> 6. Si la causa fue un bug o defecto:
>    - Aplico workaround temporal
>    - Abro PMR con IBM Support
>    - Documento RCA (Root Cause Analysis) con timeline exacto
>
> **Punto clave para la entrevista:** Nunca hago fallback automático inmediato después
> de un failover no planificado. Primero entiendo POR QUÉ failó, arreglo la causa,
> y luego hago fallback en ventana controlada. Hacer fallback ciego puede causar un
> segundo failover y ahí ya es catastrófico."

---

### P5-Follow-Up: "¿Cómo configuras un test de failover planificado?"

**✅ Respuesta modelo:**

> "Un failover planificado se hace en ventana de mantenimiento aprobada con Change
> en ServiceNow. El proceso:
>
> 1. **Pre-checks:**
>    ```
>    clRGinfo                    # Estado actual de todos los RGs
>    cltopinfo                   # Topología del cluster
>    lssrc -ls clstrmgrES        # Estado del cluster manager
>    ```
>    Verifico que el cluster está en estado STABLE y que ambos nodos están UP.
>
> 2. **Ejecuto el move controlado:**
>    ```
>    clRGmove -g rg_app_bancaria -n nodo_standby -m takeover
>    ```
>    Esto hace un graceful move del Resource Group al nodo standby:
>    - Detiene la aplicación en el nodo primario
>    - Desmonta filesystems compartidos
>    - Mueve la service IP
>    - Monta filesystems en el standby
>    - Inicia la aplicación
>
> 3. **Validación post-failover:**
>    - `clRGinfo` — el RG debe estar ONLINE en el nodo standby
>    - Verificar que la service IP responde: `ping service_ip`
>    - App team valida que la aplicación funciona
>    - Verificar I/O a storage desde el nuevo nodo
>
> 4. **Failback (si aplica):**
>    ```
>    clRGmove -g rg_app_bancaria -n nodo_primario -m takeover
>    ```
>
> 5. **Documentación:**
>    - Tiempos de RTO real vs RTO comprometido en SLA
>    - Evidencia para auditoría y BCP (Business Continuity Plan)
>
> Estas pruebas se hacen típicamente cada 6 meses o según lo requiera la regulación
> bancaria. El resultado se documenta para compliance."

---

## RONDA 6 — Linux & Herramientas Transversales (5 min) 🟣

### P6: "El JD pide RHEL 6-9 y Red Hat Satellite. ¿Cuál es tu experiencia?"

**✅ Respuesta modelo:**

> "Mi stack actual de trabajo diario es RHEL. Administro servidores RHEL 7, 8 y 9 en
> ambientes enterprise con Ansible como herramienta principal de automatización.
>
> Sobre **Red Hat Satellite**, lo conozco como la plataforma de lifecycle management
> para RHEL — es donde gestionas:
> - **Content management:** Repos, Content Views, versioning de paquetes
> - **Patching:** Errata management, scheduling de updates por grupos
> - **Provisioning:** Templates de kickstart, host groups, bare-metal y VMs
> - **Compliance:** OpenSCAP scans, DISA STIG, CIS benchmarks
> - **Inventory:** Host collections con reporting de estado de parches
>
> En paralelo, uso Ansible para la automatización que Satellite no cubre —
> configuración, hardening, validación post-patching, tareas adhoc.
>
> La combinación Satellite + Ansible es la que IBM/Red Hat recomienda para enterprise,
> y es equivalente conceptual a lo que NIM hace en el mundo AIX — provisioning
> centralizado, patching masivo, estandarización."

### P6-Follow-Up: "¿Cómo automatizarías el patching de 200 servidores Linux con Satellite y Ansible?"

**✅ Respuesta modelo:**

> "El flujo sería:
>
> 1. **Satellite:** Publico un Content View con las erratas aprobadas. Lo promuevo
>    del lifecycle environment de Dev → QA → Prod.
>
> 2. **Host Groups en Satellite:** Los 200 servidores están organizados por criticidad
>    y aplicación. Satellite me permite programar updates por grupo.
>
> 3. **Ansible (pre-patching):** Un playbook que corre antes del patching:
>    - Toma snapshot (si es VM) o backup de configuración
>    - Verifica espacio en disco
>    - Drena conexiones del load balancer si aplica
>    - Registra baseline de servicios corriendo
>
> 4. **Satellite ejecuta el patching** por waves, grupo por grupo.
>
> 5. **Ansible (post-patching):** Otro playbook que valida:
>    - Servicios críticos corriendo
>    - Kernel version esperado
>    - Aplicaciones respondiendo
>    - Si falla validación → alerta y rollback automático del snapshot
>
> Esto es exactamente el mismo approach conceptual que con NIM + ksh en AIX —
> waves, validación, rollback — solo que con tooling moderno."

---

## RONDA 7 — Situacionales / Behavioral (5 min)

### P7: "¿Cómo manejas la presión de un Major Incident a las 3 AM?"

**✅ Respuesta modelo:**

> "Con proceso, no con pánico. En banca los P1 a las 3 AM son normales, y la clave
> es tener un runbook mental:
>
> 1. **Assess:** ¿Qué está roto? ¿Cuál es el impacto al negocio? ¿Cuántos usuarios
>    afectados?
>
> 2. **Communicate:** Abro bridge call, notifico al Incident Manager, establezco
>    cadencia de updates cada 30 minutos al management.
>
> 3. **Isolate:** Antes de arreglar, entiendo qué cambió. ¿Hubo un change reciente?
>    ¿Un patching? ¿Un failover? Los cambios recientes son la causa del 80% de los P1.
>
> 4. **Fix:** Aplico el fix o workaround. Si no tengo la respuesta, escalo a IBM
>    Support (Sev1 24x7) sin demora. El orgullo no vale un SLA breach.
>
> 5. **Verify:** Confirmo con el equipo de aplicaciones que el servicio está restaurado.
>    No cierro el incidente hasta que el negocio confirme.
>
> 6. **Document:** RCA dentro de 24-48 horas con timeline, causa raíz, acciones
>    correctivas y preventivas.
>
> Lo que NO hago a las 3 AM: cambios no documentados, fixes que no puedo revertir,
> o asumir que 'ya se arregló' sin validación del equipo de app."

---

### P8: "¿Por qué quieres este rol si actualmente trabajas más con Linux?"

**✅ Respuesta modelo:**

> "Precisamente porque este rol combina las dos cosas. El JD pide AIX Y Linux —
> no es solo un rol de AIX legacy. Es un rol de modernización: migrar PowerPath a
> MPIO, ejecutar upgrades de VIOS, llevar la infraestructura AIX hacia un estado
> soportado y estable mientras el ecosistema Linux crece.
>
> Mi experiencia AIX en banca me da el contexto y el criterio para estos proyectos
> de migración y upgrade. Mi experiencia actual con Linux, Ansible y automatización
> me da las herramientas para hacerlo de forma eficiente y escalable.
>
> Además, el rol pide alguien que pueda liderar técnicamente y comunicarse con
> stakeholders — eso es lo que hago hoy como L3. Entiendo el lenguaje del negocio
> bancario, los requerimientos de compliance, y la importancia de un rollback plan
> documentado."

---

## RONDA 8 — Escenarios Críticos de Arquitectura, Kernel y Storage Complejo (15 min) 🛡️

### P9: "Un servidor en producción con base de datos Oracle reporta degradación severa por thrashing de memoria y paging al disco. ¿Cómo utilizas `svmon` y `vmo` para diagnosticar y estabilizar el kernel?"

**✅ Respuesta modelo:**

> "En AIX, el Virtual Memory Manager (VMM) maneja memoria computacional (procesos/SGA de base de datos) y memoria de cliente/permanente (cache de archivos JFS2). El síntoma clásico es que el cache de lectura/escritura de archivos empieza a robarle marcos de memoria a la base de datos, forzando a los procesos de Oracle a paginar en `hd6`.
>
> Mi secuencia de ataque es:
>
> 1. **Diagnóstico rápido con `svmon`:**
>    ```bash
>    svmon -G
>    ```
>    Reviso el ratio entre `inuse` y `virtual`, y cuántos marcos están en memoria de cliente vs computacional. Con `svmon -P -t 10` identifico si la memoria la tiene la SGA o procesos fuera de control.
>
> 2. **Tuning dinámico con `vmo`:**
>    Aplico en caliente los parámetros para forzar a AIX a desalojar el cache de archivos antes de tocar la memoria de procesos:
>    ```bash
>    vmo -p -o minperm%=5 -o maxperm%=20 -o maxclient%=20 -o lru_file_repage=0
>    ```
>    Esto garantiza que el 80% de la RAM esté blindada para la base de datos y memoria computacional.
>
> 3. **Configuración de Large Pages (16MB):**
>    Para evitar TLB (Translation Lookaside Buffer) misses masivos en memorias superiores a 64GB, configuro Large Pages dedicadas para la memoria compartida de la base de datos:
>    ```bash
>    vmo -p -o lgpg_regions=2048 -o lgpg_size=16777216 -o v_pinshm=1
>    ```
>    Y aseguro que el usuario de la base de datos tenga permisos `CAP_BYPASS_RAC_VMM` y `CAP_PROPAGATE` en `/etc/security/privs`."

---

### P10: "Tienes procesos en estado `D` (Uninterruptible Sleep) asociados a un filesystem colgado por problemas de SAN/NFS. `kill -9` no responde. ¿Cómo lo resuelves?"

**✅ Respuesta modelo:**

> "A nivel de kernel Unix/AIX, un proceso entra en estado `D` cuando invoca una llamada al sistema de I/O bloqueante (esperando al driver de disco, FC HBA o stack NFS). El kernel deliberadamente ignora las señales —incluyendo `SIGKILL` (kill -9)— para proteger la consistencia de las estructuras de datos del filesystem.
>
> El approach profesional L3 es:
>
> 1. **Identificar el dispositivo causante:**
>    ```bash
>    ps -el | grep " D "
>    ```
>    Verifico el campo `WCHAN` para ver la dirección o función del kernel donde duerme.
>
> 2. **Si es un NFS mount colgado:**
>    El servidor remoto de NFS dejó de responder y el cliente estaba montado en modo `hard`. Intento un unmount forzado:
>    ```bash
>    umount -f /mnt/nfs_share
>    ```
>    Si no responde, puedo reiniciar el subsistema de cliente NFS:
>    ```bash
>    stopsrc -g nfs && startsrc -g nfs
>    ```
>
> 3. **Si es un disco SAN (MPIO / FC):**
>    Reviso si los adaptadores perdieron el link (`fcstat fcs0`) o si hay paths en estado Failed con `lspath`. Si el equipo de storage o SAN restablece el zoning o el path, el driver responde y los procesos en `D` se liberan inmediatamente sin reiniciar.
>
> 4. **Si el hardware de storage está muerto:**
>    Si no hay recuperación posible de la LUN y los procesos impiden operar, coordino con el Incident Commander un reinicio forzado controlado (`shutdown -Fr`) mediante ventana de emergencia aprobada."

---

### P11: "En un ambiente con NPIV en dual-VIOS, una LPAR cliente pierde visibilidad de sus LUNs SAN tras una migración o mantenimiento. ¿Cómo aíslas si el problema está en el VIOS, el SAN switch o la LPAR?"

**✅ Respuesta modelo:**

> "NPIV entrega World Wide Port Names (WWPN) virtuales directamente desde el profile de la LPAR en la HMC hacia el SAN switch, usando el puerto físico del VIOS como pasarela transparente.
>
> Mi flujo de aislamiento en 3 niveles:
>
> 1. **Nivel 1 — VIO Server (Mapeo y Enlace Físico):**
>    ```bash
>    # En ambos VIOS, verificar el estado del mapeo NPIV:
>    lsmap -all -npiv
>    ```
>    Verifico que el Virtual Fibre Channel (VFC) esté en estado `LOGGED_IN` y que el adapter físico (`fcsX`) esté `ONLINE`. Con `fcstat fcsX` confirmo que el puerto físico tiene link óptico (Light detected).
>
> 2. **Nivel 2 — Fabric / SAN Switch (Zoning y Fabric Login):**
>    Cada adaptador virtual NPIV tiene DOS WWPNs asignados en la HMC (uno para operación normal y otro para Live Partition Mobility).
>    Confirmo con el equipo de SAN que el WWPN activo esté logueado en la fabric del switch (Brocade/Cisco MDS) y que el zoning contenga tanto el WWPN de la LPAR como los puertos target del storage array.
>
> 3. **Nivel 3 — LPAR Cliente (Device Discovery):**
>    ```bash
>    # En la LPAR cliente:
>    lsdev -Cc adapter | grep fcs
>    # Redescubrir adapter y discos:
>    cfgmgr -vl fcs0
>    # Confirmar paths MPIO:
>    lspath -l hdiskX
>    ```
>    Si el mapping en el VIOS está `ACTIVE` y el switch ve el WWPN, los discos deben aparecer inmediatamente en estado `Available`."

---

### P12: "Sospechas corrupción en el Object Data Manager (ODM) de AIX porque `lsdev` o `cfgmgr` arrojan errores de base de datos o fallan al configurar dispositivos. ¿Cómo lo abordas?"

**✅ Respuesta modelo:**

> "El ODM es el corazón de la configuración de AIX (`/etc/objrepos`). Si una ejecución fallida de `installp`, un crash de energía o un `cfgmgr` interrumpido deja locks o inconsistencias en clases como `CuDv` (Customized Devices) o `CuAt` (Customized Attributes):
>
> 1. **Verificar variables de entorno y locks:**
>    Verifico que `$ODMDIR` apunte a `/etc/objrepos`. Reviso si existen archivos de lock huérfanos:
>    ```bash
>    ls -l /etc/objrepos/lck* /etc/objrepos/lock*
>    rm -f /etc/objrepos/lck* /etc/objrepos/lock*
>    ```
> 
> 2. **Diagnosticar con `odmget`:**
>    ```bash
>    odmget -q "name=hdisk0" CuDv
>    ```
>    Si devuelve error de base de datos o archivo truncado, el ODM está dañado.
>
> 3. **Sincronización con el Boot Image:**
>    Si el ODM en memoria/disco difiere de la imagen de arranque:
>    ```bash
>    savebase -v
>    ```
>    El comando `savebase` sincroniza los datos del Customized Device Driver hacia el boot image.
>
> 4. **Recuperación segura:**
>    AIX mantiene respaldos de repositorios en `/usr/lib/objrepos` o backups generados durante `mksysb`. En casos severos, arrancamos en SMS Maintenance Mode con medios NIM o ISO de AIX, montamos `rootvg` y restauramos los archivos de base de datos corruptos desde un mksysb o backup previo."

---

## 📝 Checklist Final — Antes de la Entrevista

### Repasar estos comandos (los más probables en preguntas técnicas):

```bash
# PowerPath
powermt display dev=all       # Inventario de LUNs bajo PowerPath
emcpadm deinstall              # Remover PowerPath

# MPIO
lspath -l hdiskX               # Ver paths de un disco
lsattr -El hdiskX              # Ver atributos (algorithm, queue_depth)
chpath -l hdiskX -p fscsi0 -s disable/enable  # Manipular paths

# VIOS
ioslevel                       # Versión de VIOS
lsmap -all -npiv               # Mappings NPIV
lsmap -vadapter vhostX         # Mappings por adapter
mkvdev -vdev hdiskX -vadapter vhostX  # Crear mapping
backupios                      # Backup de VIOS

# NIM
lsnim -l client_name           # Estado de un cliente NIM
nim -o cust                    # Push de updates
nim -o bos_inst                # Instalación remota completa
nim -Fo reset client_name      # Reset estado del cliente
installp -C                    # Cleanup de instalaciones parciales

# PowerHA
clRGinfo                       # Estado de Resource Groups
lssrc -ls clstrmgrES           # Estado del cluster
clRGmove -g rg -n nodo -m takeover  # Move controlado

# General AIX
oslevel -s                     # Nivel exacto de AIX
errpt -a | head -60            # Errores recientes
lslpp -l fileset.*             # Verificar filesets instalados
cfgmgr                        # Redescubrir dispositivos
```

### Vocabulario que usar (suena L3):
- "Rolling upgrade" — nunca "upgrade todo junto"
- "Risk assessment e impact analysis"
- "Bridge call con IBM Support"
- "CAB approval"
- "Wave-based deployment"
- "RCA con timeline y 5-Whys"
- "Post-implementation review"
- "Compliance evidence"

### Trampas comunes que evitar:
- ❌ No confundir PowerPath (multipathing EMC) con PowerHA (clustering)
- ❌ No decir que upgradearias ambos VIOS al mismo tiempo
- ❌ No decir que harías las 50 LPARs en un solo change
- ❌ No olvidar mencionar el rollback plan — en banca es obligatorio
- ❌ No decir "SmitTY" como respuesta principal — demuestra que sabes la CLI
- ❌ No decir HACMP para versiones modernas — se llama PowerHA SystemMirror desde AIX 6.1

---

*Simulacro preparado para posición L3 AIX/Linux — Infosys 155580BR*
*Nivel de profundidad: L3 (criterio + ejecución + liderazgo)*
*Última actualización: Noviembre 2026*
