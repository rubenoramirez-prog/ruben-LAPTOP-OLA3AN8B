import asyncio
from pathlib import Path
from playwright.async_api import async_playwright

async def main():
    html_path = Path("carousel.html").resolve()
    print(f"Exporting slides from {html_path}...")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        # Viewport large enough to show the scaled container comfortably
        page = await browser.new_page(viewport={"width": 1400, "height": 1600})
        await page.goto(f"file:///{html_path.as_posix()}")

        for i in range(1, 10):
            # Activate slide i in the HTML viewer
            await page.evaluate(f"() => {{ currentSlide = {i}; updateSlides(); }}")
            await asyncio.sleep(0.3)

            # Target the carousel container element directly (exact 1080x1350)
            container = await page.query_selector(".carousel-container")
            if container:
                out_path = f"slide_{i}.png"
                await container.screenshot(path=out_path)
                print(f"✓ Guardado: {out_path}")
            else:
                print(f"✗ No se encontró el contenedor para la slide {i}")

        await browser.close()
    print("¡Exportación de las 9 láminas completada con éxito!")

if __name__ == "__main__":
    asyncio.run(main())
