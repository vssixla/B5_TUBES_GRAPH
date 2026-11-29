from playwright.sync_api import sync_playwright, expect
import argparse
import re
from app import create_server
from threading import Thread

parser = argparse.ArgumentParser(
    description="Verifikasi antarmuka melalui Chromium lokal atau Playwright."
)
parser.add_argument("--chromium", help="Path executable Chromium (opsional).")
args = parser.parse_args()
server = create_server(port=0)
Thread(target=server.serve_forever, daemon=True).start()
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=args.chromium)
    page = browser.new_page(
        viewport={"width": 1440, "height": 960}, accept_downloads=True
    )
    errors = []
    page.on("pageerror", lambda err: errors.append(str(err)))
    requests = []
    page.on("request", lambda req: requests.append(req.url))
    page.goto(f"http://127.0.0.1:{server.server_port}")
    expect(page.locator(".device")).to_have_count(58)
    expect(page.locator(".wire")).to_have_count(104)
    # Bandingkan dua graf, lalu beri tiap graf selebar layar bila diperlukan.
    panels = page.locator(".graphcard")
    width = panels.first.bounding_box()["width"]
    right = panels.nth(1).bounding_box()
    assert width > 680 and right["x"] > width and right["y"] == panels.first.bounding_box()["y"]
    page.click(".prefs summary")
    page.check("#stack")
    assert panels.first.bounding_box()["width"] > width * 1.9
    assert panels.nth(1).bounding_box()["y"] > panels.first.bounding_box()["y"]
    page.uncheck("#stack")
    page.click(".prefs summary")
    assert not any(url.endswith(("/api/cases", "/api/benchmark")) for url in requests)
    assert page.locator(".graphcard .count, .eventline, #bench, #caseSelect").count() == 0
    assert page.locator(".graphcard h2").all_text_contents() == ["Kruskal", "Dynamic MST"]
    assert not page.locator(".paneltop p").count()

    for panel in panels.all():
        assert panel.locator(".map-tools button").all_text_contents() == ["+", "−", "Fit"]
        # Pusat penanda yang diukur pada PNG, dalam piksel.
        assert panel.locator(".map svg").evaluate("""svg => {
            const im = svg.querySelector(".denah").getBBox();
            const box = svg.viewBox.baseVal;
            if (im.x !== box.x || im.y !== box.y || im.width !== box.width ||
                im.height !== box.height || im.width !== 1525 || im.height !== 1175) return false;
            const centers = {N01: [1162,1069], N15: [245,773], N16: [178,168],
                             N24: [1218,436], N26: [167,294], N29: [603,907]};
            return Object.entries(centers).every(([id, [x,y]]) => {
                const pos = svg.querySelector('[data-node="' + id + '"]').transform.baseVal.getItem(0).matrix;
                return Math.hypot(im.x+x-pos.e, im.y+y-pos.f) < 4;
            });
        }""")
    left, right_panel = panels.all()
    base = left.locator(".map svg").get_attribute("viewBox")
    left.get_by_role("button", name="Perbesar Kruskal").click()
    assert left.locator(".map svg").get_attribute("viewBox") != base
    assert right_panel.locator(".map svg").get_attribute("viewBox") == left.locator(".map svg").get_attribute("viewBox")
    page.click(".prefs summary")
    page.uncheck("#sync")
    page.click(".prefs summary")
    right_panel.get_by_role("button", name="Fit denah Dynamic MST").click()
    assert right_panel.locator(".map svg").get_attribute("viewBox") == base
    assert left.locator(".map svg").get_attribute("viewBox") != base
    left.get_by_role("button", name="Perkecil Kruskal").click()
    zoomed_back = left.locator(".map svg").get_attribute("viewBox")
    assert all(abs(float(a) - float(b)) < 1e-6 for a, b in zip(zoomed_back.split(), base.split()))
    left.locator("[data-zoom=fit]").click()
    page.click(".prefs summary")
    page.check("#sync")
    page.click(".prefs summary")
server.shutdown()
server.server_close()
