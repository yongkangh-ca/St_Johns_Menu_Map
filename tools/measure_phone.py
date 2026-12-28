"""Measures how much computing the website needs on a phone.

    uv run python tools/measure_phone.py

It opens the page like a phone does (small touch screen) and makes the processor 4 times slower.
Google's Lighthouse uses the same number to imitate a middle-class phone. Then it does what a
visitor does, and reads from the browser how long the page's main thread worked. The main thread
runs the code and the layout, so while it works the page cannot answer a tap.

It is an estimate. The work of the graphics chip is not counted, and a faster computer gives lower
numbers. Compare numbers only from the same computer. tests/test_phone_speed.py checks the limits.
"""

import gzip
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from playwright.sync_api import CDPSession, Page

PROJECT_FOLDER = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_FOLDER))

from tools.hidden_browser import open_browser_page  # noqa: E402

PHONE = {"viewport": {"width": 390, "height": 844}, "device_scale_factor": 3, "is_mobile": True, "has_touch": True}
TIMES_SLOWER = 4
# After each step the page may still draw or move the map
SETTLE_MS = 1_000
IDLE_MS = 5_000
SWIPE_PIXELS = 600
SWIPE_PIXELS_PER_SECOND = 1_500
MAP_MIDDLE = (195, 140)
LIST_MIDDLE = (195, 780)
MAP_PICTURE_PIXELS = 256

# The browser reports every task over 50 ms: long enough for a person to notice
REMEMBER_LONG_TASKS = """
    window.longTasks = [];
    new PerformanceObserver((list) => window.longTasks.push(...list.getEntries().map((task) => task.duration)))
      .observe({ type: "longtask", buffered: true });
"""


@dataclass
class Measurement:
    step: str
    work_ms: float
    longest_wait_ms: float


def measure_visit(page: Page) -> list[Measurement]:
    """Do one visit, step by step, and measure each step."""
    page.add_init_script(REMEMBER_LONG_TASKS)
    session = page.context.new_cdp_session(page)
    session.send("Performance.enable")
    session.send("Emulation.setCPUThrottlingRate", {"rate": TIMES_SLOWER})
    steps: dict[str, Callable[[], None]] = {
        "Open the page": lambda: open_page(page),
        "Swipe through the list": lambda: swipe(session, LIST_MIDDLE, down=-SWIPE_PIXELS),
        "Move the map": lambda: swipe(session, MAP_MIDDLE, right=-SWIPE_PIXELS // 4),
        "Zoom the map out": lambda: page.tap(".leaflet-control-zoom-out"),
        "Type a search": lambda: page.locator("#search-box").press_sequentially("sushi", delay=150),
        "Clear the search": lambda: page.fill("#search-box", ""),
        "Untick a kind of place": lambda: page.tap("[data-category='bar']"),
        "Tick a food": lambda: tick_food(page),
        "Open a chain": lambda: page.locator("#results .chain .card-name").first.tap(),
        "Open a place": lambda: page.locator("#results .card-name").first.tap(),
    }
    measurements = [measure_step(page, session, step, action) for step, action in steps.items()]
    idle = measure_step(page, session, "Do nothing for 5 seconds", lambda: page.wait_for_timeout(IDLE_MS))
    return [*measurements, idle]


def measure_step(page: Page, session: CDPSession, step: str, action: Callable[[], None]) -> Measurement:
    work_before = read_work_ms(session)
    page.evaluate("window.longTasks = []")
    action()
    page.wait_for_timeout(SETTLE_MS)
    longest_wait_ms = page.evaluate("Math.max(0, ...window.longTasks)")
    return Measurement(step, read_work_ms(session) - work_before, longest_wait_ms)


def read_work_ms(session: CDPSession) -> float:
    metrics = {metric["name"]: metric["value"] for metric in session.send("Performance.getMetrics")["metrics"]}
    return metrics["TaskDuration"] * 1000


def open_page(page: Page) -> None:
    page.goto("/")
    page.locator("#results .card").first.wait_for()


def tick_food(page: Page) -> None:
    page.tap("#food-choices summary")
    page.locator("#food-boxes input").first.tap()


def swipe(session: CDPSession, start: tuple[int, int], right: int = 0, down: int = 0) -> None:
    session.send("Input.synthesizeScrollGesture", {
        "x": start[0], "y": start[1], "xDistance": right, "yDistance": down,
        "speed": SWIPE_PIXELS_PER_SECOND, "gestureSourceType": "touch",
    })


def use_one_map_picture(page: Page) -> None:
    """Use a piece of the README picture for the whole map: the same work each time, and no internet."""
    page.goto((PROJECT_FOLDER / "docs" / "images" / "map.png").as_uri())
    square = {"x": 0, "y": 0, "width": MAP_PICTURE_PIXELS, "height": MAP_PICTURE_PIXELS}
    picture = page.screenshot(clip=square, scale="css")
    page.route("https://tile.openstreetmap.org/**", lambda route: route.fulfill(body=picture, content_type="image/png"))


def measure_download() -> tuple[int, int]:
    """The size of the website's own files in bytes: as they are, and compressed like Render sends them."""
    files = [path.read_bytes() for path in (PROJECT_FOLDER / "site").rglob("*") if path.is_file()]
    return sum(map(len, files)), sum(len(gzip.compress(file)) for file in files)


def main() -> None:
    with open_browser_page(**PHONE) as page:
        use_one_map_picture(page)
        measurements = measure_visit(page)
        memory_mb = page.evaluate("performance.memory.usedJSHeapSize") / 1_000_000
        element_count = page.evaluate("document.querySelectorAll('*').length")
    print(f"A phone {TIMES_SLOWER} times slower than this computer:\n")
    print(f"{'Step':<28}{'Work':>10}{'Longest wait':>16}")
    for measurement in measurements:
        print(f"{measurement.step:<28}{measurement.work_ms:>7.0f} ms{measurement.longest_wait_ms:>13.0f} ms")
    print(f"{'Whole visit':<28}{sum(m.work_ms for m in measurements):>7.0f} ms")
    full_size, compressed_size = measure_download()
    print(f"\nDownload: {full_size / 1000:.0f} KB, {compressed_size / 1000:.0f} KB compressed (without map pictures)")
    print(f"Memory of the page's code: {memory_mb:.1f} MB. Elements on the page: {element_count}")


if __name__ == "__main__":
    main()
