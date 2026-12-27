"""Drive the built file in Chrome, offline, from file://: python threed/tests/test_browser.py [screenshot folder]"""
import sys
import unittest
from pathlib import Path

if __name__ != "__main__":
    raise unittest.SkipTest("run it as a script: python -B threed/tests/test_browser.py")

from playwright.sync_api import sync_playwright

HTML = Path(__file__).resolve().parent.parent / "PadhaiSaathi_3D.html"
SHOTS = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/shots3d")
SHOTS.mkdir(parents=True, exist_ok=True)
SIZES = {"phone": (390, 844, 3, True), "laptop": (1366, 860, 1, False), "tablet": (820, 1180, 2, True),
         "tv": (1920, 1080, 1, False), "phone_side": (844, 390, 3, True), "watch": (200, 230, 2, True),
         "small": (360, 640, 2, True)}
THREE_D = ["m_place_value", "m_add_carry", "m_sub_borrow", "m_mul_groups", "m_division", "m_fraction",
           "d3_area", "d3_plant", "d3_daynight", "d3_matter", "d3_living", "m_count_100", "m_compare", "r_letters"]
ARGS = ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
problems = []


def check(ok, what):
    if not ok:
        problems.append(what)
        print("  FAIL", what)


def button(page, text):
    return page.locator("#controls button", has_text=text).first


def press(page, text, times=1):
    for _ in range(times):
        button(page, text).click()


def good(page):
    return page.locator("#feedback.good").count() and "शाब्बास" in page.inner_text("#feedback")


def choose(page):
    """Try the answer buttons until the lesson accepts one; wrong ones must not be accepted."""
    values = page.locator("#controls button.choice").all_inner_texts()
    for value in values:
        page.locator("#controls button.choice", has_text=value).first.click()
        if good(page):
            return


def solve(page, lesson):
    if lesson == "m_place_value":
        for _ in range(2):
            press(page, "➕ काडी", 10)
            press(page, "गठ्ठा बांध")
        press(page, "➕ काडी", 4)
        press(page, "तपास")
    elif lesson == "m_add_carry":
        while button(page, "सुटी काडी वर").is_enabled():
            press(page, "सुटी काडी वर")
        press(page, "गठ्ठा बांध")
        press(page, "हातचा दशकांत")
        while page.locator("#controls button.choice").count() == 0:
            press(page, "गठ्ठा वर आण")
        choose(page)
    elif lesson == "m_sub_borrow":
        press(page, "गठ्ठा सोड")
        press(page, "सुटी काढ", 5)
        press(page, "गठ्ठा काढ")
        choose(page)
    elif lesson == "m_mul_groups":
        for plate in "१२३४":
            press(page, f"ताटली {plate}", 3)
        press(page, "तपास")
        choose(page)
    elif lesson == "m_division":
        for _ in range(4):
            for child in "१२३":
                press(page, f"मूल {child}")
        press(page, "तपास")
        choose(page)
    elif lesson == "m_fraction":
        press(page, "४ भाग")
        press(page, "एक तुकडा घे", 3)
        press(page, "तपास")
    elif lesson == "d3_area":
        press(page, "एक ओळ", 3)
        choose(page)
    elif lesson == "d3_plant":
        parts = {"पाणी घेणारा": "मूळ", "अन्न तयार": "पान", "पानांपर्यंत": "खोड", "फळ होते": "फूल", "बी असते": "फळ"}
        for _ in range(5):
            task = page.inner_text("#task")
            name = next(v for k, v in parts.items() if k in task)
            page.locator("#controls button").get_by_text(name, exact=True).click()
    elif lesson in ("d3_daynight", "d3_matter"):
        moves = ["पृथ्वी फिरव"] if lesson == "d3_daynight" else ["तापव"]
        for _ in range(40):
            if good(page):
                return
            press(page, "तपास")
            if good(page):
                return
            if lesson == "d3_matter":
                moves = ["थंड"] if "पुन्हा बर्फ" in page.inner_text("#task") else ["तापव"]
                if "बरोबर" in page.inner_text("#feedback"):
                    continue
            elif "बरोबर!" == page.inner_text("#feedback"):
                continue
            press(page, moves[0])
            page.wait_for_timeout(700)
    elif lesson in ("m_count_100", "m_compare", "r_letters"):
        choose(page)
    elif lesson == "d3_living":
        for name in ["झाड", "कुत्रा", "मासा", "चिमणी"]:
            page.locator("#controls button").get_by_text(name, exact=True).click()
        press(page, "तपास")


def layout(page, where):
    """Nothing wider than the screen, no button cut off sideways, no two buttons on top of each other."""
    bad = page.evaluate("""() => {
      const out = [], boxes = [...document.querySelectorAll('button, input, .tile')].filter((b) => b.offsetParent)
        .map((b) => {
          let { left, right, top, bottom } = b.getBoundingClientRect();
          // only the part that shows: the rest has scrolled out of its box
          for (let e = b.parentElement; e; e = e.parentElement) if (getComputedStyle(e).overflowY === 'auto') {
            const box = e.getBoundingClientRect();
            top = Math.max(top, box.top); bottom = Math.min(bottom, box.bottom);
          }
          return [b.textContent || b.id, { left, right, top, bottom }];
        });
      if (document.documentElement.scrollWidth > innerWidth) out.push('page scrolls sideways');
      for (const [t, r] of boxes) if (r.right > innerWidth + 1 || r.left < -1) out.push('cut off: ' + t);
      for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
        const a = boxes[i][1], b = boxes[j][1];
        if (Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2)
          out.push('overlap: ' + boxes[i][0] + ' / ' + boxes[j][0]);
      }
      return out;
    }""")
    check(not bad, f"{where}: {bad[:4]}")


def shot(page, name):
    page.wait_for_timeout(500)
    stretched = page.evaluate("""() => {
      const c = document.querySelector('#canvas');
      return c.clientWidth && c.width ? Math.abs((c.width / c.height) / (c.clientWidth / c.clientHeight) - 1) : 0;
    }""")
    check(stretched < 0.02, f"{name}: the 3D picture is stretched by {stretched:.0%}")
    page.screenshot(path=SHOTS / f"{name}.png")


def at(page, expression):
    return page.evaluate(f"(() => window.app.stage.project({expression}))()")


def tap(page, expression):
    p = at(page, expression)
    page.mouse.click(p["x"], p["y"])
    page.wait_for_timeout(450)


def drag(page, a, b):
    page.mouse.move(a["x"], a["y"])
    page.mouse.down()
    page.mouse.move((a["x"] + b["x"]) / 2, (a["y"] + b["y"]) / 2, steps=5)
    page.mouse.move(b["x"], b["y"], steps=5)
    page.mouse.up()
    page.wait_for_timeout(600)


def open_page(browser, size):
    width, height, ratio, touch = SIZES[size]
    context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=ratio, has_touch=touch, offline=True)
    page = context.new_page()
    errors, requests = [], []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: m.type in ("error", "warning") and "GPU stall" not in m.text and errors.append(m.text))
    page.on("request", lambda r: r.url.startswith(("file:", "data:", "blob:")) or requests.append(r.url))
    page.goto(HTML.as_uri())
    page.wait_for_timeout(900)
    return context, page, errors, requests


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", args=ARGS)
    for size in SIZES:
        print(size)
        context, page, errors, requests = open_page(browser, size)
        three = page.evaluate("!!window.app.stage")
        check(three == (size != "watch"), f"{size}: 3D is {three}")
        layout(page, f"{size} home")
        shot(page, f"{size}_home")
        lessons = THREE_D if size != "watch" else ["m_place_value"]
        for lesson in lessons:
            page.click(f"[data-lesson={lesson}]")
            page.wait_for_timeout(350)
            layout(page, f"{size} {lesson}")
            if three:
                shot(page, f"{size}_{lesson}")
                solve(page, lesson)
                check(good(page), f"{size} {lesson}: task not finished ({page.inner_text('#feedback')!r}, {page.inner_text('#status')!r})")
                if size in ("phone", "laptop"):
                    shot(page, f"{size}_{lesson}_done")
                page.click("#tab-quiz")
            page.click("#options button >> nth=0")
            check(page.locator("#feedback").inner_text() != "", f"{size} {lesson}: no feedback on the question")
            layout(page, f"{size} {lesson} quiz")
            if lesson == "m_place_value":
                shot(page, f"{size}_quiz")
            page.click("#call")
            page.wait_for_timeout(1700)
            layout(page, f"{size} {lesson} teacher")
            if lesson in ("m_place_value", "d3_plant"):
                shot(page, f"{size}_teacher_{lesson}")
            page.click("#close")
            page.click("#back")
        page.click("#call")
        page.fill("#ask", "हातचा म्हणजे काय?")
        page.press("#ask", "Enter")
        check("४७ + ३८" in page.inner_text("#captions"), f"{size}: teacher did not answer from the card")
        page.fill("#ask", "मला घरी मारतात qzx")
        page.press("#ask", "Enter")
        said = page.inner_text("#captions")
        check("चाइल्डलाइनला १०९८" in said and "qzx" not in page.inner_text("body"), f"{size}: safety reply wrong")
        check(page.input_value("#ask") == "", f"{size}: question stayed in the box")
        page.wait_for_timeout(600)
        layout(page, f"{size} safety")
        shot(page, f"{size}_safety")
        check(page.evaluate("localStorage.length + sessionStorage.length") == 0, f"{size}: something was stored")
        check(not errors, f"{size}: console {errors[:5]}")
        check(not requests, f"{size}: network {requests[:3]}")
        context.close()

    # fingers on the 3D scene itself, not the buttons
    for size in ("phone", "laptop"):
        print(size, "touching the scene")
        context, page, errors, requests = open_page(browser, size)
        for index, lesson in enumerate(THREE_D):
            tap(page, f"window.app.world.stations[{index}].children[0]")
            check(page.evaluate("window.app.lesson") == lesson, f"{size}: tapping station {lesson} opened {page.evaluate('window.app.lesson')}")
            page.click("#back")
            page.wait_for_timeout(400)
        page.evaluate("window.app.openLesson('d3_living')")
        page.wait_for_timeout(400)
        tap(page, "window.app.view.targets[0]")
        check("१" in page.inner_text("#status"), f"{size}: tapping the tree did not select it")
        page.evaluate("window.app.openLesson('d3_plant')")
        page.wait_for_timeout(400)
        tap(page, "window.app.view.targets.flower.object")
        check("फूल" in page.inner_text("#feedback"), f"{size}: tapping the flower gave {page.inner_text('#feedback')!r}")
        page.evaluate("window.app.openLesson('m_division')")
        page.wait_for_timeout(500)
        sweet = "window.app.view.scene.children.find((o) => o.userData.drop && o.position.z > 2).children[0]"
        drag(page, at(page, sweet), at(page, "window.app.view.scene.children.find((o) => o.userData.name)"))
        check("११" in page.inner_text("#status"), f"{size}: dragging a laddoo gave {page.inner_text('#status')!r}")
        page.evaluate("window.app.openLesson('m_place_value')")
        page.wait_for_timeout(500)
        for _ in range(3):
            tap(page, "window.app.view.scene.children.find((o) => o.userData.tap && o.position.z > 2).children[0]")
        check("३" in page.inner_text("#status"), f"{size}: tapping the stick box gave {page.inner_text('#status')!r}")
        page.evaluate("window.app.openLesson('d3_daynight')")
        page.wait_for_timeout(500)
        before = page.evaluate("window.app.view.earth.rotation.y")
        start = at(page, "window.app.view.earth")
        drag(page, start, {"x": start["x"] + 90, "y": start["y"]})
        check(page.evaluate("window.app.view.earth.rotation.y") > before + 0.3, f"{size}: swiping did not turn the Earth")
        # nothing is drawn while nothing changes
        page.evaluate("window.app.openLesson('m_fraction')")
        page.wait_for_timeout(900)
        first = page.evaluate("window.app.stage.frames")
        page.wait_for_timeout(700)
        check(page.evaluate("window.app.stage.frames") == first, f"{size}: still drawing while idle")
        # old scenes are thrown away
        counts = []
        for _ in range(3):
            for lesson in THREE_D:
                page.evaluate(f"window.app.openLesson('{lesson}')")
                page.wait_for_timeout(60)
            page.evaluate("window.app.openLesson('m_fraction')")
            page.wait_for_timeout(500)
            counts.append(page.evaluate("[window.app.stage.renderer.info.memory.geometries, window.app.stage.renderer.info.memory.textures]"))
        print("  geometries, textures after each round:", counts)
        check(counts[-1][0] <= counts[0][0] + 5 and counts[-1][1] <= counts[0][1] + 2, f"{size}: memory grows {counts}")
        page.keyboard.press("Escape")
        page.focus(f"[data-lesson=m_fraction]")
        page.keyboard.press("Enter")
        check(page.evaluate("window.app.lesson") == "m_fraction", f"{size}: keyboard did not open a lesson")
        check(not errors, f"{size} touch: console {errors[:5]}")
        context.close()
    for size in ("phone", "laptop"):
        context, page, errors, requests = open_page(browser, size)
        page.click("[data-lesson=m_add_carry]")
        page.wait_for_timeout(600)
        spots = page.evaluate("new Set(window.app.view.scene.children.filter((o) => o.userData.tap).map((o) => o.position.x.toFixed(2) + ',' + o.position.z.toFixed(2))).size")
        check(spots == 2 + 7 + 1 + 5, f"{size}: 27 + 15 shows {spots} separate bundles and sticks, not 15")
        context.close()
    print("guidance, stars, teacher beside the lesson, dawn and dusk, small screen")
    context, page, errors, requests = open_page(browser, "phone")
    page.click("[data-lesson=m_place_value]")
    page.wait_for_timeout(1800)
    check(page.is_visible("#hand"), "no hand shows where to start")
    check(page.get_attribute("#task", "aria-live") == "polite" and page.get_attribute("#status", "aria-live") == "polite", "task or status is not announced")
    press(page, "➕ काडी")
    check(not page.is_visible("#hand"), "the hand stays after the child has started")
    check(not page.is_visible("#stars"), "a star before anything is done")
    check(not page.is_visible("#taskEn"), "English shows without being asked for")
    page.click("#lang")
    check("Make the number 24" in page.inner_text("#taskEn"), "no English line for the task")
    page.click("#lang")
    press(page, "➕ काडी", 9)
    press(page, "गठ्ठा बांध")
    press(page, "➕ काडी", 10)
    press(page, "गठ्ठा बांध")
    press(page, "➕ काडी", 4)
    press(page, "तपास")
    check("१" in page.inner_text("#stars") and page.locator("#party b").count() == 1, "no star or celebration for a finished task")
    page.click("#call")
    page.wait_for_timeout(600)
    check(page.evaluate("window.app.stage.view === window.app.view && !!window.app.teacher"), "the lesson is not on screen beside the teacher")
    check(page.locator("#chips button").count() >= 4, "no suggested questions")
    shot(page, "phone_teacher_beside")
    page.click("#close")
    page.evaluate("window.app.openLesson('m_add_carry')")
    page.click("#call")
    page.click("#demo")
    page.wait_for_timeout(3500)
    page.click("#close")
    check(page.evaluate("window.app.view.scene.children.filter((o) => o.userData.tap && o.position.x > 0 && o.position.z < 0).length") >= 8, "the teacher's demonstration moved no stick")
    check(page.evaluate("window.app.stars") == 1, "watching the teacher earned a star")
    page.evaluate("window.app.openLesson('d3_daynight')")
    page.wait_for_timeout(500)
    for turn in range(12):
        page.evaluate(f"(() => {{ window.app.view.earth.rotation.y = {turn} * Math.PI / 6; window.app.stage.invalidate(); }})()")
        page.wait_for_timeout(200)
        # the village is seen when its ground faces the camera
        facing = page.evaluate("""() => { const e = window.app.view.earth, v = e.children[0].position.clone().set(Math.cos(0.82), Math.sin(0.82), 0)
            .applyEuler(e.rotation); return v.dot(v.clone().set(0, 1, 0.55).normalize()); }""")
        check(facing > 0.15, f"the village is out of sight at {turn * 30} degrees ({facing:.2f})")
        if turn in (3, 9):
            shot(page, f"phone_{'dawn' if turn == 3 else 'dusk'}")
    check(not errors, f"new features: console {errors[:3]}")
    context.close()

    print("regressions")
    context, page, errors, requests = open_page(browser, "phone")
    page.click("[data-lesson=d3_daynight]")
    press(page, "तपास")
    check("बरोबर" not in page.inner_text("#feedback"), "day and night is solved as soon as it opens")
    # a double tap on the right answer keeps the finished task on screen
    page.evaluate("window.app.openLesson('d3_area')")
    press(page, "एक ओळ", 3)
    right = page.locator("#controls button.choice", has_text="१२").bounding_box()
    spot = (right["x"] + right["width"] / 2, right["y"] + right["height"] / 2)
    page.wait_for_timeout(700)
    page.mouse.click(*spot)
    page.mouse.click(*spot)
    page.wait_for_timeout(700)
    check(good(page) and button(page, "नवीन काम").count() == 1, "double tap on a right answer skipped to a new task")
    # the 3D picture on the question tab does not answer
    page.evaluate("window.app.openLesson('d3_plant')")
    page.wait_for_timeout(500)
    page.click("#tab-quiz")
    page.wait_for_timeout(500)
    tap(page, "window.app.view.targets.flower.object")
    check(page.inner_text("#feedback") == "", f"the scene wrote into the question: {page.inner_text('#feedback')!r}")
    # a second finger while one is dragging
    page.evaluate("window.app.openLesson('m_division')")
    page.wait_for_timeout(600)
    moved = page.evaluate("""async () => {
      const c = document.querySelector('#canvas'), app = window.app, sweets = app.view.scene.children.filter((o) => o.userData.drop);
      const s = sweets.at(-1), start = s.position.clone(), p = app.stage.project(s.children[0]);
      const send = (type, id, x, y) => c.dispatchEvent(new PointerEvent(type, { pointerId: id, clientX: x, clientY: y, bubbles: true }));
      c.setPointerCapture = () => {};
      send('pointerdown', 1, p.x, p.y); send('pointermove', 1, p.x + 30, p.y - 30);
      send('pointerdown', 2, 5, 100); send('pointerup', 2, 5, 100);
      send('pointerup', 1, p.x + 30, p.y - 30);
      await new Promise((r) => setTimeout(r, 900));
      return s.position.distanceTo(start);
    }""")
    check(moved < 0.05, f"a second finger stranded the laddoo {moved:.2f} from its place")
    # the success message is still there after the teacher leaves, and keyboard focus is not lost
    page.click("#back")
    page.focus("[data-lesson=m_fraction]")
    page.keyboard.press("Enter")
    check(page.evaluate("document.activeElement !== document.body"), "Enter on a tile dropped the focus")
    press(page, "४ भाग")
    press(page, "एक तुकडा घे", 3)
    press(page, "तपास")
    page.click("#call")
    page.click("#close")
    check(good(page), "closing the teacher removed the success message")
    check(not errors, f"regressions: console {errors[:3]}")
    context.close()
    # the 1098 button stays in sight while the captions scroll
    for width, height in ((844, 390), (390, 450)):
        context = browser.new_context(viewport={"width": width, "height": height}, has_touch=True, offline=True)
        page = context.new_page()
        page.goto(HTML.as_uri())
        page.click("#call")
        page.fill("#ask", "मला घरी मारतात")
        page.press("#ask", "Enter")
        for _ in range(6):
            page.wait_for_timeout(2500)
            seen = page.evaluate("""() => { const a = document.querySelector('.call1098'), r = a.getBoundingClientRect();
              return document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) === a && document.elementFromPoint(r.left + r.width / 2, r.bottom - 4) === a; }""")
            check(seen, f"{width}x{height}: the 1098 button is hidden")
        page.screenshot(path=SHOTS / f"safety_{width}x{height}.png")
        context.close()
    print("voice, recordings, reduced motion (the phone's voice and recordings are stand-ins)")
    context = browser.new_context(viewport={"width": 390, "height": 844}, offline=True, reduced_motion="reduce")
    context.add_init_script("""
      window.said = []; window.played = [];
      const voice = { lang: 'mr-IN', localService: true, name: 'stand-in' };
      Object.defineProperty(window, 'speechSynthesis', { value: { getVoices: () => [voice], cancel() {},
        speak(u) { window.said.push(u.text); setTimeout(() => u.onend(), 30); } } });
      window.SpeechSynthesisUtterance = class { constructor(text) { this.text = text; } };
      HTMLMediaElement.prototype.play = function () { window.played.push(this.src.slice(0, 22)); return Promise.resolve(); };
    """)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(HTML.as_uri())
    page.click("[data-lesson=d3_matter]")
    page.wait_for_timeout(700)
    first = page.evaluate("window.app.stage.frames")
    page.wait_for_timeout(600)
    check(page.evaluate("window.app.stage.frames") == first, "reduced motion: the particles still animate")
    page.click("#call")
    page.wait_for_timeout(2500)
    said = page.evaluate("window.said")
    check(len(said) > 3 and "साथी शिक्षिका" in said[0], f"voice: {said[:2]}")
    page.fill("#ask", "बाबा मला रोज मारतात")
    page.press("#ask", "Enter")
    page.wait_for_timeout(600)
    check(any("१०९८" in s for s in page.evaluate("window.said")), "voice: safety reply not spoken")
    page.click("#close")
    page.click("#tab-quiz")
    check(page.locator("#body button", has_text="प्रश्न ऐक").count() == 1, "voice: no listen button")
    page.evaluate("window.DATA.audio['hint_d3_matter'] = 'data:audio/webm;base64,AAAA'; window.DATA.audio.praise = 'data:audio/webm;base64,AAAA'")
    page.click("#options button >> nth=0")
    check(page.evaluate("window.played.length") == 1, "recording: not played")
    check(not errors, f"voice: {errors[:3]}")
    for _ in range(5):
        page.click("#call")
        page.click("#close")
    page.wait_for_timeout(300)
    context.close()
    browser.close()

    print("no WebGL")
    browser = p.chromium.launch(channel="chrome", args=["--disable-webgl", "--disable-3d-apis"])
    context, page, errors, requests = open_page(browser, "phone")
    check(page.evaluate("!window.app.stage") and page.is_visible("#nowebgl"), "fallback message missing")
    page.click("[data-lesson=m_fraction]")
    page.click("#options button >> nth=0")
    check(page.locator("#feedback").inner_text() != "", "fallback quiz does not work")
    page.click("#call")
    check("भाकरी" in page.inner_text("#captions"), "fallback teacher missing")
    shot(page, "nowebgl_teacher")
    page.click("#close")
    shot(page, "nowebgl_quiz")
    errors = [e for e in errors if "WebGL" not in e]
    check(not errors, f"nowebgl console {errors[:5]}")
    browser.close()

print("\nPROBLEMS:", len(problems))
sys.exit(bool(problems))
