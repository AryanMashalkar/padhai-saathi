"use strict";
// Voice answers with the browser's speech recognition. In Chrome this NEEDS INTERNET: the audio goes to Google.
function matchSpoken(said, options) {
  const plain = (t) => t.toLowerCase().replace(/[०-९]/g, (d) => "०१२३४५६७८९".indexOf(d)).replace(/[\s,।.?]/g, "");
  const heard = plain(said);
  const exact = options.findIndex((o) => plain(o.text) === heard);
  if (exact >= 0) return exact;
  const places = [["पहिला", "पहिले", "पहला"], ["दुसरा", "दुसरे", "दूसरा"], ["तिसरा", "तिसरे", "तीसरा"], ["चौथा", "चौथे"]];
  return places.findIndex((words) => words.some((w) => heard.includes(w)));
}
function listen(language, item, buttons, note) {
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) return void (note.textContent = "Voice answers need Chrome.");
  const r = new Recognition();
  r.lang = language;
  r.onstart = () => (note.textContent = "ऐकत आहे… (needs internet)");
  r.onerror = (e) => (note.textContent = e.error === "network" ? "Voice answers need internet. Tap instead." : "ऐकू आले नाही. बटण दाबा.");
  r.onresult = (e) => {
    const said = e.results[0][0].transcript, at = matchSpoken(said, item.options);
    note.textContent = `ऐकले: ${said}` + (at < 0 ? " · बटण दाबा" : "");
    if (at >= 0 && !buttons[at].disabled) buttons[at].click();
  };
  r.start();
}
if (typeof module !== "undefined") module.exports = matchSpoken;
