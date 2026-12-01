# enviar_whatsapp_pachuca.ps1
# Automatiza la apertura de chats de WhatsApp con mensajes personalizados para prospectos en Pachuca.

$prospectos = @(
    @{
        Nombre = "One Fit Center"
        Categoria = "Gimnasio / Fitness"
        Telefono = "527713604054"
        Script = "Hola One Fit Center, estuve buscando gimnasio aquí en Pachuca y noté que su Instagram está sin precios claros ni horarios actualizados; la gente pregunta por DM y tardan horas en responder. Ayudo a negocios locales a resolver esto en <1 hora: Mini-Landing de horarios, costos e inscripción rápida con enlace directo a WhatsApp/pago. Todo por $1,000 MXN, pago contra entrega (lo ves funcionando y me pagas). ¿Te late si te muestro un ejemplo rápido de 1 min?"
    },
    @{
        Nombre = "Ortodontica Boutique"
        Categoria = "Clínica Dental"
        Telefono = "527711633004"
        Script = "Hola Ortodontica Boutique, estuve buscando clínica dental aquí en Pachuca y noté que no tienen botón de WhatsApp directo en Google Maps y pierden pacientes que buscan citas urgentes. Ayudo a negocios locales a resolver esto en <1 hora: Optimización de ficha Google Maps + Botón WhatsApp flotante + Landing de citas. Todo por $1,000 MXN, pago contra entrega (lo ves funcionando y me pagas). ¿Te late si te muestro un ejemplo rápido de 1 min?"
    },
    @{
        Nombre = "Dra. Gabriela Vidal"
        Categoria = "Rehabilitación Oral"
        Telefono = "527712216188"
        Script = "Hola Dra. Gabriela Vidal, estuve buscando opciones de salud dental en Zona Plateada y noté que su sitio web no tiene CTA de WhatsApp directo. Ayudo a clínicas en Pachuca a resolver esto en <1 hora: Optimización de Google Maps + Botón flotante + Landing de citas ($1,000 MXN, pago contra entrega). ¿Te muestro un ejemplo rápido?"
    },
    @{
        Nombre = "Centro Dental e Implantología"
        Categoria = "Implantes / Urgencias"
        Telefono = "527717937207"
        Script = "Hola Centro Dental e Implantología, estuve buscando opciones de urgencias dentales en Pachuca y noté oportunidades de mejora en su presencia de Google Maps. Ayudo a clínicas a capturar pacientes urgentes con optimización exprés y landing de citas en <1 hora ($1,000 MXN, pago contra entrega). ¿Te muestro un ejemplo?"
    },
    @{
        Nombre = "Oniria Café"
        Categoria = "Cafetería Pet-Friendly"
        Telefono = "527712900312"
        Script = "Hola Oniria Café, estuve viendo opciones en Pachuca y noté que se puede mejorar la experiencia con un menú digital interactivo para mesas y pedidos rápidos por WhatsApp. Lo dejamos listo en <1 hora por $1,000 MXN (pago contra entrega). ¿Te muestro un ejemplo rápido?"
    }
)

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "  CAMPAÑA WHATSAPP B2B PACHUCA — 5 PROSPECTOS TOP" -ForegroundColor Yellow
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host ""

foreach ($p in $prospectos) {
    Write-Host "--------------------------------------------------------" -ForegroundColor DarkGray
    Write-Host "Negocio: $($p.Nombre) ($($p.Categoria))" -ForegroundColor Green
    Write-Host "Teléfono: $($p.Telefono)" -ForegroundColor Yellow

    $encodedMessage = [System.Net.WebUtility]::UrlEncode($p.Script)
    $url = "https://wa.me/$($p.Telefono)?text=$encodedMessage"

    Write-Host "Abriendo WhatsApp Web..." -ForegroundColor Cyan
    Start-Process $url

    Write-Host ""
    Write-Host "Presiona ENTER para abrir el siguiente prospecto (o Ctrl+C para salir)..." -ForegroundColor Magenta
    Read-Host
}

Write-Host "¡Campaña de prueba finalizada con éxito!" -ForegroundColor Green
