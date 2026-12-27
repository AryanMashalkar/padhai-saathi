# Padhai Saathi app (demo)

Start, from the folder above this one:  `python demo_screen/app.py`  then open http://127.0.0.1:8000
On Windows you can double-click `start.bat`. First time only: `pip install -r requirements.txt`.
Phone on the same Wi-Fi: `python demo_screen/app.py --lan` and open the address it prints.
Each start makes a new simulated class.

## Two-minute click path
1. Live diagnosis. Tap ७१५ for 47 + 38. "One wrong answer: the tool does not judge yet."
2. Press "Play a child who forgets to carry". The map turns red and walks back to tens and ones.
3. Read the verdict at the top.
4. Teacher tab: tomorrow's 15 minutes, groups, class map. "English" switches the language.
5. "Simulate tomorrow's session": before and after for the group. Say "these answers are simulated".
"New story" resets.

## Say this honestly
It is a web app served by a laptop, not an installed phone app, and it has no AI model. All children are simulated.
Read-aloud works only if the device has an offline Marathi or Hindi voice; try it before the pitch.
The new Marathi on screen and the lesson content need a Marathi reader's check.

## Other pages
Paper sheet (print, tick, type in), Parent slips, Schools (simulated), Proof (simulated benchmark), Cost calculator, Record voice (laptop only).
Review forms: /static/review.html and /static/content_review.html (94 Marathi questions).
Print them from the browser.

## If it fails live
Play the recorded video. To restart: close the window and start again.

## Added later
- **Add any chapter:** in the phone file, "Add a chapter" loads a CSV (see phone/sample_chapter.csv). Answers are not checked.
- **Speaking Marathi offline:** record on the laptop ("Record voice"), then run `make_phone.bat`. The phone file then
  asks the question, reads the hint and praises in your voice, in aeroplane mode.
- **Phone app** `phone/PadhaiSaathi_all_devices.html`: send it to an Android phone and open it in Chrome. No laptop or internet.
  Its rules match the laptop's on 1,500 made-up cases (tests/test_phone.py, needs Node.js). Not yet tried on a real phone.
  Rebuild after content changes: `python phone/build.py`. Includes Hindi for maths and a small English preview.
- **Voice answers** (mic button): Chrome sends the audio to Google, so it NEEDS INTERNET. Tapping always works.
- **Small AI model** (`--model gemma3:1b`, with Ollama): OFF by default. Keep it off for the pitch. In a test of
  gemma 3 1B on the 16 lesson cards, only 4 replies passed the automatic checks, and even a passing one taught wrong maths.
- **Before/after test**: a practice run of the pilot measurement. The demo erases data on restart.
- New Marathi, Hindi and English text is unreviewed.
- **All subjects and screens** (same file): maths 1-8 (answers worked out by code), English, Hindi, Marathi, science, social.
  These are unchecked drafts, a few topics per subject, NOT the NCERT, CBSE, ICSE or State Board syllabus.
  Fits phone, tablet, laptop, TV browser (arrow keys, 1-4) and a watch-sized screen. Tested only as screen sizes
  in desktop Chrome, not on real devices. An Apple Watch has no web browser.

## 3D classroom and class quiz
- Open `threed/PadhaiSaathi_3D.html` in Chrome (works offline).
- Class quiz: see `quiz/README.md`.
