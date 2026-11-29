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

    # Slider vertikal hanya memengaruhi raster denah pada kedua algoritma.
    status = page.locator("#plan-level")
    slider = page.locator("#plan-opacity")
    layer = page.locator(".layer-control summary")
    layer.click()
    slider.focus()
    slider.press("Home")
    expect(status).to_have_text("0%")
    assert all(o == "0" for o in page.locator(".denah").evaluate_all("els=>els.map(e=>getComputedStyle(e).opacity)"))
    expect(page.locator(".wire")).to_have_count(104)
    expect(page.locator(".device")).to_have_count(58)
    slider.press("End")
    expect(status).to_have_text("100%")
    slider.press("ArrowDown")
    expect(status).to_have_text("99%")
    box = slider.bounding_box()
    page.mouse.click(box["x"]+box["width"]/2, box["y"]+box["height"]-1)
    expect(status).to_have_text("0%")
    page.mouse.click(box["x"]+box["width"]/2, box["y"]+box["height"]/2)
    assert 47 <= int(status.inner_text().strip("%")) <= 53
    current = status.inner_text()
    slider.press("Escape")
    assert not slider.is_visible()

    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    assert page.evaluate("window.scrollY") > 100
    assert abs(page.locator(".mast").bounding_box()["y"]) < 1
    page.evaluate("window.scrollTo(0, 0)")
    page.click("#burn")
    expect(page.locator("#hint")).to_contain_text("terlebih dahulu")
    page.click("#build")
    page.click("#pause")
    assert page.locator("#play").is_enabled()
    page.click("#skip")
    expect(page.locator("#results")).to_contain_text("184,42 m")
    page.click("[data-view=dynamic_mst]")
    assert not page.locator("[data-algo=kruskal]").is_visible()
    panel = page.locator("[data-algo=dynamic_mst]")
    before = panel.locator("svg").get_attribute("viewBox")
    panel.locator("[data-zoom=in]").click()
    assert panel.locator("svg").get_attribute("viewBox") != before
    panel.locator("[data-zoom=fit]").click()
    assert panel.locator("svg").get_attribute("viewBox") == before
    page.click("[data-view=both]")
    # Klik kabel pada midpoint rute yang dihasilkan renderer.
    edge = panel.locator("[data-edge=R03] .hit")
    pos = edge.evaluate("""p=>{const q=p.getPointAtLength(p.getTotalLength()*.36);
                          const xy=new DOMPoint(q.x,q.y).matrixTransform(p.getScreenCTM());
                          return [xy.x,xy.y]}""")
    page.mouse.click(*pos)
    assert page.locator("#edge").input_value() == "R03"
    # Geser dari area kosong kanvas, kemudian pulihkan viewBox.
    canvas = panel.locator(".map svg")
    box = canvas.bounding_box()
    page.mouse.move(box["x"] + 8, box["y"] + 8)
    page.mouse.down()
    page.mouse.move(box["x"] + 48, box["y"] + 23, steps=4)
    page.mouse.up()
    assert canvas.get_attribute("viewBox") != before
    panel.locator("[data-zoom=fit]").click()
    page.fill("#edge", "R88")
    page.click("#burn")
    expect(page.locator("#hint")).to_contain_text("tidak ditemukan")
    page.fill("#edge", "R01, R01")
    page.click("#burn")
    expect(page.locator("#hint")).to_contain_text("duplikat")
    page.click(".prefs summary")
    page.check("#audio")
    page.check("#ids")
    page.check("#weights")
    assert "m" in page.locator(".wirelabel").first.text_content()
    page.check("#route")
    page.fill("#edge", "R51")
    assert page.locator(".physical-route").first.get_attribute("d") is not None
    page.uncheck("#route")
    page.uncheck("#ids")
    page.uncheck("#weights")
    page.click(".prefs summary")
    page.fill("#edge", "R03")
    page.click("#burn")
    expect(page.locator("#alarm")).to_have_js_property("paused", False)
    assert (
        page.locator(".flame").evaluate_all(
            "es=>es.filter(e=>getComputedStyle(e).display!=='none').length"
        )
        == 2
    )
    page.click("#pause")
    expect(page.locator("#alarm")).to_have_js_property("paused", True)
    page.select_option("#speed", "20")
    page.click("#play")
    expect(page.locator("#skip")).to_be_disabled(timeout=9000)
    expect(page.locator("#alarm")).to_have_js_property("paused", True)
    assert (
        page.locator(".flame").evaluate_all(
            "es=>es.filter(e=>getComputedStyle(e).display!=='none').length"
        )
        == 0
    )
    expect(page.locator("#results")).to_contain_text("193,30 m")
    assert "replacement" in panel.locator("[data-edge=R04]").get_attribute("class")
    page.fill("#edge", "R03")
    page.click("#burn")
    expect(page.locator("#hint")).to_contain_text("sudah rusak")
    page.fill("#edge", "R51,R52")
    page.click("#burn")
    page.click("#skip")
    expect(page.locator("#shared")).to_contain_text("18/29")
    assert panel.locator(".device.offline").count() == 11
    for result in page.locator(".resultdetail").all():
        expect(result).to_be_visible()
        assert re.fullmatch(r"Kabel terpilih: R\d{2}(, R\d{2})*\.", result.inner_text())
    page.click("#experiment>summary")
    body = page.locator("body").inner_text()
    for removed in ("Benchmark komputasi", "Uji skenario terpisah", "Hitung ulang semua sambungan",
                    "Perbarui pohon sebelumnya", "Animasi mengikuti langkah perhitungan Python."):
        assert removed not in body
    for kind in ["csv", "json"]:
        with page.expect_download() as pending:
            page.click("#" + kind)
        assert pending.value.suggested_filename.endswith(kind)
    page.click("#reset")
    expect(page.locator("#csv")).to_be_disabled()
    expect(panel.locator(".wire.broken")).to_have_count(0)
    expect(page.locator("#history")).to_contain_text("Belum ada")
    page.click("#build")
    page.click("#skip")
    page.fill("#edge", "R03")
    page.click("#burn")
    page.click("#reset")
    expect(page.locator("#alarm")).to_have_js_property("paused", True)
    expect(page.locator("#skip")).to_be_disabled()
    page.set_viewport_size({"width": 390, "height": 844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert page.locator(".course").is_visible()
    assert page.locator(".graphcard").first.bounding_box()["width"] > 360
    assert page.locator(".graphcard").nth(1).bounding_box()["y"] > page.locator(".graphcard").first.bounding_box()["y"]
    for panel in panels.all():
        panel.locator("[data-zoom=in]").click()
        panel.locator("[data-zoom=fit]").click()
        assert panel.locator(".map svg").get_attribute("viewBox") == base
    expect(status).to_have_text(current)
    assert not errors, errors
    print(
        "PASS Chromium desktop/mobile · build, validation, dual/single, zoom/fit, opacity slider, sticky header, wider panels, traces, audio lifecycle, batch cuts, MSF, reset, exports."
    )
    browser.close()
server.shutdown()
server.server_close()
