# Padhai Saathi

An offline learning companion prototype for government-school children, in Marathi and Hindi.

**Live site:** https://aryanmashalkar.github.io/padhai-saathi/ (3D classroom: `/3d.html`)

| Folder | What is in it |
| --- | --- |
| `docs/` | The built website (maths by Balbharati chapter for Std 3 to 9, other subjects as drafts, 3D classroom) |
| `website_source/` | Python that builds the website: `cd website_source && python3 build.py` (needs Pillow) |
| `laptop_demo/` | Root-cause diagnosis demo, teacher dashboard, class quiz, phone app and 3D source |

Run the laptop demo: `cd laptop_demo`, `pip install -r requirements.txt`, then `python demo_screen/app.py`.

## Screens
![Phone screens](screenshots/phone.png)
![Laptop view](screenshots/laptop.png)
<img src="screenshots/progress.png" width="320" alt="Progress screen with sample data">

**Progress analytics:** questions answered, first-try accuracy, chapters practised, stars, subject bars, chapters to revise and recent tests. It stays on the device; nothing is sent anywhere. The progress screenshot shows sample data.

## Status
Prototype. Lessons and questions are our own drafts and have **not been reviewed by a teacher**.
Language textbook lessons are not written yet. Accuracy figures come from simulated children only.
No AI model is used in the running app.
