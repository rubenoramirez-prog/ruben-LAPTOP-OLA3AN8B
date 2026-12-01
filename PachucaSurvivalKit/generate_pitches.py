"""generate_pitches.py
Genera correos y notas de LinkedIn personalizados para cuentas B2B Linux L3.

Uso:
    python generate_pitches.py --csv accounts.csv --outdir outreach_generated/

Requisitos:
    pip install pandas jinja2
"""

from __future__ import annotations

import argparse
import csv
import re
import unicodedata
from pathlib import Path
from textwrap import dedent

import pandas as pd
from jinja2 import Environment  # texto plano: autoescape OFF (evita & ')

ENV = Environment(autoescape=False, trim_blocks=True, lstrip_blocks=True)

EMAIL_TEMPLATE = dedent("""
Asunto: {{ subject }}

Estimado equipo de {{ company }}:

Vi que trabajan en {{ actividad_corta }}. Tengo experiencia L3 en RHEL, automatización con Ansible, Terraform y ambientes híbridos.

{{ dolor }}

Ofrezco dos opciones para su entorno Linux crítico:

Opción 1 - Runbook de hardening CIS RHEL 9: Mi runbook automatiza más de 85 controles en menos de una hora, entregando evidencias audit-ready listas para auditoría. Incluye 85+ controles CIS (filesystem, bootloader, kernel, servicios, sysctl, firewalld, auditd, logrotate, cron/at, SSH, PAM, passwords, account defaults, file permissions) aplicados de forma idempotente y reversible.

Opción 2 - Audit de vulnerabilidades y remediación: Realizo un audit completo de su infraestructura Linux identificando riesgos críticos, brechas de cumplimiento y quick wins de mitigación. Entregue un roadmap de 30 días con priorización por riesgo, sin cambios en producción sin autorización. Incluye reporte ejecutivo y evidencia para auditorías SOC2/PCI-DSS.

Ambas opciones incluyen:
• Sprint técnico de 48 horas para identificar riesgos y quick wins
• Roadmap de 30 días sin cambios en producción sin autorización
• Evidencia lista para auditoría
• Runbook CIS RHEL 9 con Ansible (para la Opción 1)

¿Quién sería la persona adecuada para conversar sobre apoyo por proyecto o capacidad de overflow? Si encaja, agendamos 15 minutos esta semana.

Saludos,
{{ sender_name }}
{{ sender_title }} | {{ sender_company }}
{{ sender_phone }} | {{ sender_email }}
""").strip()

LINKEDIN_NOTE_TEMPLATE = dedent("""
Hola equipo de {{ company }}: vi su trabajo en {{ actividad_corta }}. Soy especialista Linux L3 (RHEL, Ansible, Terraform) y ofrezco un sprint de 48 h para identificar riesgos y quick wins sin tocar producción, más audit de vulnerabilidades para ambientes críticos. ¿Quién lidera validación técnica? Saludos, {{ sender_name }}
""").strip()

DOLOR = {
    "Muy alta": "En entornos Linux críticos como el suyo, el MTTR y la deuda de hardening suelen escalar rápido.",
    "Alta": "Operar infraestructura Linux crítica suele acumular backlog de hardening, patching y documentación.",
    "Media-alta": "Como integrador, la capacidad L3 temporal y los runbooks documentados marcan la diferencia con sus clientes.",
    "Media": "El crecimiento trae inconsistencia en servidores; la automatización la resuelve antes de que sea deuda.",
}

SENDER = {
    "sender_name": "Ruben Ramírez",
    "sender_title": "Linux L3 Specialist",
    "sender_company": "RR_LinuxSupport",
    "sender_phone": "+52 55 13726858",
    "sender_email": "rubeno.ramirez@gmail.com",
}


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")
    return text or "cuenta"


def actividad_corta(actividad: str) -> str:
    return actividad.split(".")[0].strip().rstrip(",")


def build_email(row: pd.Series) -> str:
    company = str(row["company"])
    act = str(row.get("actividad", company))
    subject = f"Sprint técnico Linux L3 para {company} — {actividad_corta(act)}"
    dolor = DOLOR.get(str(row.get("prioridad_comercial", "")), DOLOR["Alta"])
    return ENV.from_string(EMAIL_TEMPLATE).render(
        subject=subject,
        company=company,
        actividad_corta=actividad_corta(act),
        dolor=dolor,
        **SENDER,
    )


def build_linkedin_note(row: pd.Series) -> str:
    company = str(row["company"])
    first_name = company.split()[0] if pd.notna(company) else ""
    actividad = row.get("actividad", company)
    return ENV.from_string(LINKEDIN_NOTE_TEMPLATE).render(
        company=company,
        actividad_corta=actividad_corta(actividad),
        **SENDER,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Genera pitches personalizados desde CSV.")
    parser.add_argument("--csv", type=Path, required=True, help="Ruta a accounts.csv")
    parser.add_argument("--outdir", type=Path, default=Path("outreach_generated"), help="Directorio de salida")
    parser.add_argument("--region", default=None, help="Filtra por región (ej. Hidalgo, CDMX, ZMVM)")
    args = parser.parse_args()

    outdir: Path = args.outdir
    outdir.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(args.csv)
    required = {"priority", "company", "region", "actividad", "prioridad_comercial"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"CSV sin columnas requeridas: {missing}")

    df = df.sort_values("priority")
    if args.region:
        df = df[df["region"] == args.region]

    for _, row in df.iterrows():
        slug = slugify(str(row["company"]))
        email_text = build_email(row)
        linkedin_text = build_linkedin_note(row)

        (outdir / f"{slug}_email.txt").write_text(email_text, encoding="utf-8")
        (outdir / f"{slug}_linkedin.txt").write_text(linkedin_text, encoding="utf-8")

        n = len(linkedin_text)
        flag = "OK" if n <= 300 else "¡LARGO! (>300)"
        print(f"{slug}: linkedin={n} chars [{flag}]")

    print(f"\nGenerados pitches para {len(df)} cuentas en {outdir.resolve()}")


if __name__ == "__main__":
    main()