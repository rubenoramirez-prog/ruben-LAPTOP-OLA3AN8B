# Last-Minute Interview Checklist — L3 AIX/Linux (Infosys)

> **Date:** Today
> **Position:** L3 AIX/Linux Administrator (Ref: 155580BR)
> **Goal:** Review the core technical pillars and behavioral guidelines in 20-30 minutes before the call.

---

## 🎯 1. Your Elevator Pitch (First 2 Minutes)
*When invited to introduce yourself, deliver this narrative:*

> "I have 5 to 7 years of hands-on experience administering mission-critical AIX and Linux enterprise environments within the Mexican financial sector. I've worked extensively with AIX 5.3 through 7.2 across IBM Power5 to Power8 hardware. My scope covered the full infrastructure stack: virtualization via HMC and VIO Servers, high availability with PowerHA SystemMirror, and automated provisioning using NIM. 
> 
> Currently, my technical focus has evolved toward modern Linux (RHEL), Terraform, Ansible, and hybrid cloud architectures. However, the L3 enterprise mindset I developed in AIX remains identical: rigorous planning, ITIL change management, documented rollback plans, and zero surprises in production. 
> 
> This role at Infosys caught my attention precisely because it bridges my deep enterprise AIX background — especially upcoming migration and modernization initiatives like PowerPath-to-MPIO — with modern infrastructure automation."

---

## 🛠️ 2. The 3 Core Pillars You MUST Master

### 🔴 Pillar A: PowerPath to Native MPIO Migration
- **What is it?** Migrating SAN multipathing control from EMC's proprietary PowerPath driver to AIX's native Path Control Module (PCM).
- **Mental Walkthrough / Answer Flow:**
  1. **Discovery:** Full inventory using `powermt display dev=all`, mapping WWNs, VGs, and application dependencies.
  2. **Preparation:** Install PCM filesets (`devices.fcp.disk.*`), take full `mksysb` backups, and build an `alt_disk_install` rootvg clone for express rollback.
  3. **Execution (One LPAR at a time):** Stop apps -> Unmount filesystems -> Vary off and export VG -> Deinstall PowerPath (`emcpadm deinstall`) -> Run `cfgmgr` to discover native MPIO disks -> Verify paths with `lspath` -> Re-import VG referencing the PVID (`importvg -y vgname hdiskX`).
  4. **Validation:** Intensive `errpt` and `iostat` monitoring for 48–72 hours.

### 🟡 Pillar B: VIOS Upgrades (3.x ➔ 4.x)
- **Golden Rule:** **Rolling upgrade (never upgrade both VIO Servers simultaneously).**
- **Mental Walkthrough / Answer Flow:**
  1. Verify Power System firmware compatibility.
  2. Capture all mappings using `lsmap -all -npiv` and take complete backups via `backupios` to external NFS.
  3. Upgrade the secondary VIOS while the primary VIOS absorbs all network and storage traffic.
  4. Verify `ioslevel`, re-establishment of client LPAR paths (`lspath`), and SEA status (`entstat`).
  5. Wait 24 hours for stability before repeating the process on the primary VIOS.

### 🟢 Pillar C: NIM (Network Installation Manager)
- **What is it?** Centralized provisioning and mass patching (e.g., 50+ LPARs).
- **Key Concepts:** `lpp_source` (fileset repository), `SPOT` (boot image), `nim -o cust` (remote patching), `installp -C` (cleanup of partial installs).
- **Strategy:** Execute in **waves** (starting with non-critical QA/Dev up to production), avoiding any risky "Big Bang" approach.

---

## 🚨 3. The 5 Golden Rules for Panel Responses

1. **STAR Framework for Incidents:** Situation, Task, Action, Result. (Example: Unplanned PowerHA failover caused by SAN path timeout).
2. **Rollback is Mandatory in Banking:** Always state that you secured an `mksysb`, `alt_disk`, or `backupios` before touching production. An L3 without a rollback plan is an immediate red flag in financial IT.
3. **Use ITIL / ServiceNow Terminology:** Speak in terms of RFC (Request for Change), CAB approval, Impact Assessment, Major Incidents, RCAs (Root Cause Analysis), and SLAs.
4. **Explain Logic over Exact Syntax:** If you blank on an exact command flag, state: *"I would verify the exact syntax in IBM documentation, but the technical approach is..."*
5. **Communicate as a Technical Lead:** Demonstrate that you don't just execute commands, but coordinate actively with Storage, Network, Application Owners, and IBM Support during live bridge calls.

---

## ⚡ 3.5. Rapid-Fire L3 Edge Cases (Instant Reflexes)
*High-pressure questions interviewers use to test production survival instincts:*

1. **"How do you replace a rootvg mirror disk live without rebooting?"**
   - **Reflex:** `unmirrorvg rootvg hdisk1` $\rightarrow$ `reducevg rootvg hdisk1` $\rightarrow$ `rmdev -dl hdisk1` $\rightarrow$ Physical hot-swap $\rightarrow$ `cfgmgr` $\rightarrow$ `extendvg rootvg hdisk1` $\rightarrow$ `mirrorvg -S -c 2 rootvg hdisk1` $\rightarrow$ **`bosboot -ad /dev/hdisk1`** $\rightarrow$ `bootlist -m normal hdisk0 hdisk1`. *(The `bosboot` command is the golden keyword they listen for).*

2. **"Paging space hits 95% triggering SIGDANGER/SIGKILL. How do you resolve it live?"**
   - **Reflex:** Expand immediately: `chps -s 8 hd6` (or `mkps` on another VG). Tune VMM to throttle file system cache: `vmo -p -o minperm%=5 -o maxclient%=20 -o lru_file_repage=0`.

3. **"Device busy or SCSI reservation conflict when importing a VG?"**
   - **Reflex:** Storage reservation policy. Update across paths/VIOS: `chdev -l hdiskX -a reserve_policy=no_reserve`.

4. **"What happens if a SEA failover Control Channel drops?"**
   - **Reflex:** Risk of network split-brain. Without keepalives, the backup VIOS assumes the primary died and activates, causing broadcast storms and MAC flapping on upstream switches.

5. **"NIM netboot hanging on LED code / TFTP timeout?"**
   - **Reflex:** Check `/bootptab` on NIM master, ensure `bootpd`/`tftpd` daemons are running, verify UDP port 69 firewall rules, and check SPOT NFS export permissions (`showmount -e`).

---

## ⏱️ 4. Quick-Reference Command Cheat Sheet

```bash
# System & Diagnostics
oslevel -s                  # Exact AIX maintenance level (TL + SP)
errpt -a | head -50         # Recent system error log

# Storage & MPIO
lspv                        # Physical volumes and PVIDs
lspath -l hdisk0            # Verify MPIO paths
powermt display dev=all     # PowerPath device inventory

# VIOS
ioslevel                    # Current VIOS version
lsmap -all                  # Virtual SCSI / NPIV mappings

# Clustering
clRGinfo                    # Resource Group status (PowerHA)
lssrc -ls clstrmgrES        # Cluster manager status

# NIM
lsnim -l client_name        # NIM client state
nim -o cust                 # Push updates/fixes remotely
```

---
**Best of luck in your interview today! You have the exact background, structured methodology, and domain expertise to nail it.** 🚀
