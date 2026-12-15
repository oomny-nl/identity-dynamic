# /// script
# requires-python = ">=3.12"
# dependencies = ["playwright==1.66.0"]
# ///
"""Exercise a running local desk and record browser frames, pacing only reading time."""

import subprocess
import sys
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

STEPS = (
    ("open", 200, 0),
    ("delegate", 200, 0),
    ("risk", 200, 0),
    ("write", 403, 0),
    ("review", 200, 0),
    ("write", 200, 1),
    ("leave", 200, 1),
    ("write", 403, 1),
)
POINTER = """
() => {
 const p = document.createElement('div');
 p.id='pointer';
 p.style.cssText='position:fixed;z-index:200;pointer-events:none;width:38px;height:38px;'+
   'border-radius:50%;border:3px solid #b65200;background:#ffb6326b;'+
   'box-shadow:0 0 0 3px #fff;transform:translate(-50%,-50%)';
 document.body.append(p);
}
"""


def move(page: Page, start: tuple, action: str) -> tuple:
    """Follow the actual button bounds, including after the note list grows."""
    button = page.locator(f'[data-action="{action}"]')
    target = button.bounding_box()
    if not target or not button.is_enabled():
        raise RuntimeError(f"Check button {action}")
    x, y = target["x"] + target["width"] / 2, target["y"] + target["height"] / 2
    frames = []
    for i in range(1, 9):
        t = i / 8
        u = t * t * (3 - 2 * t)
        pos = (start[0] + (x - start[0]) * u, start[1] + (y - start[1]) * u)
        page.mouse.move(*pos)
        page.evaluate(
            """([x,y])=>Object.assign(document.getElementById('pointer').style,
            {left:x+'px', top:y+'px', display:'block'})""",
            pos,
        )
        frames.append(page.screenshot())
    return frames, (x, y)


def capture(page: Page, lang: str, folder: Path) -> list[bytes]:
    """Record each click and compare the read-back with the expected persisted count."""
    page.goto(f"http://127.0.0.1:8787/#{lang}")
    page.wait_for_selector("#notice:not(:empty)")
    with page.expect_response("**/step/reset"):
        page.locator('[data-action="reset"]').click()
    page.wait_for_function("() => !document.querySelector('[data-action=reset]').disabled")
    page.evaluate(POINTER)
    page.locator("#pointer").evaluate("p=>p.style.display='none'")
    initial = page.screenshot()
    (folder / f"identity-dynamic.{lang}.png").write_bytes(initial)
    frames = [initial] * 16
    cursor = (640, 148)
    for index, (action, status, count) in enumerate(STEPS):
        motion, cursor = move(page, cursor, action)
        frames.extend(motion)
        with page.expect_response(f"**/step/{action}") as event:
            page.mouse.click(*cursor)
        page.wait_for_function("() => !document.querySelector('[data-action=reset]').disabled")
        page.locator("#pointer").evaluate("p=>p.style.display='none'")
        observed = page.request.get("http://127.0.0.1:8787/state").json()["notes"]
        if event.value.status != status or observed != count:
            raise RuntimeError(f"Unexpected result at step {index + 1}")
        if not page.locator("#count").inner_text().startswith(f"{count} "):
            raise RuntimeError("The case and screen counts differ")
        print(lang, action, status, observed, flush=True)
        result = page.screenshot()
        (folder / f"{lang}-{index}.png").write_bytes(result)
        frames.extend([result] * 30)
    return frames


def encode(frames: list[bytes], target: Path) -> None:
    """Hold each observed result on screen for six seconds."""
    command = [
        "timeout",
        "0",
        "ffmpeg",
        "-nostdin",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "image2pipe",
        "-vcodec",
        "png",
        "-framerate",
        "5",
        "-i",
        "pipe:0",
        "-an",
        "-c:v",
        "libx264",
        "-threads",
        "2",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(target),
    ]
    subprocess.run(command, input=b"".join(frames), check=True)


def run(folder: Path) -> None:
    """Capture only the known local synthetic case in a fresh browser context."""
    folder.mkdir(exist_ok=True, parents=True)
    with sync_playwright() as runtime:
        browser = runtime.chromium.launch(channel="msedge")
        for lang in ("nl", "en"):
            page = browser.new_page(viewport={"width": 1280, "height": 850})
            frames = capture(page, lang, folder)
            page.close()
            encode(frames, folder / f"identity-dynamic.{lang}.mp4")
        browser.close()


if __name__ == "__main__":
    run(Path(sys.argv[1]))
