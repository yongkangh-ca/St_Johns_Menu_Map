"""Checks that the website stays light enough for a phone, with all real places and without the internet.

tools/measure_phone.py explains how it measures, and shows the numbers. The limits here are about
three times the numbers of December 2026, because other tests run at the same time.
"""

from tools.hidden_browser import open_browser_page
from tools.measure_phone import PHONE, measure_download, measure_visit, use_one_map_picture

MOST_WORK_MS = {"Open the page": 2_500, "Do nothing for 5 seconds": 100}
MOST_WORK_FOR_OTHER_STEPS_MS = 1_500
LONGEST_WAIT_MS = 800
MOST_DOWNLOAD_BYTES = 150_000


def test_a_visit_on_a_phone_needs_little_computing():
    with open_browser_page(**PHONE) as page:
        use_one_map_picture(page)
        measurements = measure_visit(page)
    for measurement in measurements:
        limit_ms = MOST_WORK_MS.get(measurement.step, MOST_WORK_FOR_OTHER_STEPS_MS)
        assert 0 < measurement.work_ms < limit_ms, measurement
        assert measurement.longest_wait_ms < LONGEST_WAIT_MS, measurement


def test_the_website_is_a_small_download():
    _full_size, compressed_size = measure_download()
    assert compressed_size < MOST_DOWNLOAD_BYTES
