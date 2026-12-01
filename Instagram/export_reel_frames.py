import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def main():
    html_path = Path("reel_vertical.html").resolve()
    print(f"Exporting vertical reel frames from {html_path}...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # 9:16 viewport size preview
        page = await browser.new_page(viewport={"width": 1200, "height": 2000})
        await page.goto(f"file:///{html_path.as_posix()}")

        for i in range(1, 8):
            # Activate beat i in the HTML viewer
            await page.evaluate(f"() => {{ showBeat({i}); }}")
            await asyncio.sleep(0.3)

            # Target the reel container element directly (exact 1080x1920)
            container = await page.query_selector(".reel-container")
            if container:
                out_path = f"reel_beat_{i}.png"
                await container.screenshot(path=out_path)
                print(f"✓ Guardado: {out_path}")
            else:
                print(f"✗ No se encontró el contenedor para el beat {i}")

        await browser.close()
    print("¡Exportación de los 7 frames verticales completada con éxito!")

if __name__ == "__main__":
    asyncio.run(main())
