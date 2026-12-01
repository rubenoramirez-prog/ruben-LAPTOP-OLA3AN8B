# enviar_hidalgo.ps1
# Abre cada correo ya redactado en tu cliente de correo predeterminado (mailto:)
# Solo revisa y dale a "Enviar"

$ErrorActionPreference = "Stop"

$outdir = Join-Path $PSScriptRoot "outreach_hidalgo"
if (-not (Test-Path $outdir)) {
    Write-Error "No se encontró la carpeta $outdir"
    exit 1
}

$emails = Get-ChildItem -Path $outdir -Filter "*_email.txt" | Sort-Object Name

Write-Host "Se encontraron $($emails.Count) correos de Hidalgo." -ForegroundColor Cyan
Write-Host "Se abrirá un correo por vez. Revisa y envía manualmente." -ForegroundColor Yellow
Write-Host ""

foreach ($file in $emails) {
    $content = Get-Content -Path $file.FullName -Raw -Encoding UTF8
    $lines = $content -split "`n"

    # Extraer asunto (línea que empieza con "Asunto:")
    $asuntoLine = $lines | Where-Object { $_ -match "^Asunto:" }
    if ($asuntoLine.Count -eq 0) {
        Write-Warning "No se encontró asunto en $($file.Name), se omite."
        continue
    }
    $asunto = $asuntoLine[0].Substring("Asunto:".Length).Trim()

    # Cuerpo: todo después de la primera línea en blanco
    $blankIndex = [array]::IndexOf($lines, "")
    if ($blankIndex -lt 0) { $blankIndex = 1 }
    $cuerpo = $lines[$blankIndex..($lines.Length - 1)] -join "`n"
    $cuerpo = [System.Net.WebUtility]::UrlEncode($cuerpo)
    $asuntoEnc = [System.Net.WebUtility]::UrlEncode($asunto)

    $mailto = "mailto:?subject=$asuntoEnc&body=$cuerpo"

    Write-Host "Abriendo: $($file.BaseName)" -ForegroundColor Green
    Start-Process $mailto

    # Pausa para que revises antes del siguiente
    Write-Host "Presiona ENTER para abrir el siguiente (o Ctrl+C para cancelar)..."
    Read-Host
}

Write-Host "Listo. Se abrieron todos los correos de Hidalgo." -ForegroundColor Cyan
