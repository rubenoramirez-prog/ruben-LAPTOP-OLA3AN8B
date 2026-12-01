# enviar_hidalgo_simple.ps1 - Versión segura para Windows PowerShell 5.1
# Abre cada correo ya redactado en tu cliente de correo predeterminado (Outlook, etc.)

$ErrorActionPreference = "Stop"

$outdir = "C:\ProyectosIA\PachucaSurvivalKit\outreach_hidalgo"
if (-not (Test-Path $outdir)) {
    Write-Error "Carpeta no encontrada: $outdir"
    exit 1
}

$emails = Get-ChildItem -Path $outdir -Filter "*_email.txt" | Sort-Object Name

Write-Host "Abriendo correos de Hidalgo ($($emails.Count) archivos)..." -ForegroundColor Cyan

foreach ($file in $emails) {
    Write-Host "Abriendo $($file.Name)..." -ForegroundColor Green
    $content = Get-Content -Path $file.FullName -Raw -Encoding UTF8
    $lines = $content -split "`n"

    # Asunto: primera línea que empieza con "Asunto:"
    $subjectLine = $lines | Where-Object { $_ -match "^Asunto:" } | Select-Object -First 1
    if (-not $asuntoLine) {
        Write-Warning "No se encontró asunto en $($file.Name), se omite"
        continue
    }
    $subject = $asuntoLine.Substring(8).Trim()  # "Asunto: " tiene 8 caracteres

    # Cuerpo: todo después de la primera línea en blanco
    $blankIndex = [array]::IndexOf($lines, "")
    if ($blankIndex -lt 0) { $blankIndex = 1 }
    $bodyLines = $lines[$blankIndex..($lines.Length - 1)] -join "`n"
    $body = $bodyLines -replace "`r", ""  # eliminar \r

    $mailto = "mailto:?subject=$($subject) & body=$($body)"
    Write-Host "Abriendo $($file.Name) (Asunto: $($subject.Substring(0, 30)))..." -ForegroundColor Cyan

    Start-Process "mailto:" -ArgumentList "mailto:?subject=$($subject) & body=$($body)" -NoNewWindow -PassThru -WindowStyle Normal

    Write-Host "Listo. Presiona ENTER para el siguiente..." -ForegroundColor Cyan
    Read-Host "Presiona ENTER para continuar..."