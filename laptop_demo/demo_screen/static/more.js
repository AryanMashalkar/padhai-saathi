"use strict";
// The pages beside the main demo: paper sheet, parent slips, schools, proof, cost and voice recording.
const card = (...children) => { const d = el("div", null, "card"); d.append(...children); return d; };
const button = (text, run, cls = "big noprint") => { const b = el("button", text, cls); b.onclick = () => run(b).catch(fail); return b; };
const extras = async () => (await fetch("/demo/extras")).json();
const post = (path, body, type) => fetch(path, { method: "POST", body, headers: { "Content-Type": type } });
const DIGITS = ["अ", "ब", "क", "ड"];

const pages = {
  async paper() {
    const { sheet } = await extras();
    const learners = await teacher("/v1/learners");
    const who = el("select", null, "noprint");
    who.append(...learners.map((l) => { const o = el("option", l.learner_code + (l.learner_code === cfg.hero ? " (live child)" : "")); o.value = l.learner_code; return o; }));
    who.value = cfg.hero;
    const questions = sheet.map((q, n) => {
      const d = el("div", `${mr(n + 1)}) ${q.prompt.mr}`, "sheetq");
      d.append(el("br"), ...q.options.map((o, i) => {
        const label = el("label"), radio = el("input");
        radio.type = "radio"; radio.name = q.id; radio.value = o.id;
        label.append(radio, ` ${DIGITS[i]}) ${o.text}`);
        return label;
      }));
      return d;
    });
    const result = el("p");
    const save = button("Save typed answers and diagnose", async () => {
      const answers = Object.fromEntries([...document.querySelectorAll("#more input:checked")].map((r) => [r.name, r.value]));
      const reply = await post("/demo/paper", JSON.stringify({ learner: who.value, answers }), "application/json");
      result.textContent = reply.ok ? (await reply.json()).explanation[lang] : "Mark at least one answer.";
    });
    return [card(el("h2", "गणित सराव पत्रिका · क्रमांक: ________"),
      el("p", "No device needed: print, let the child tick on paper, then type the ticks in here.", "noprint"),
      button("Print the sheet", async () => print(), "noprint"), ...questions, who, " ", save, result)];
  },
  async slips() {
    const [{ family }, groups] = await Promise.all([extras(), teacher("/v1/class/groups")]);
    const slips = groups.flatMap((g) => g.learners.map((code) => {
      const d = card(el("b", `पालकांसाठी चिठ्ठी · ${code}`), el("p", `तुमचे मूल सध्या हे शिकत आहे: ${g.root_skill_name.mr}`),
        el("p", `घरी ५ मिनिटे: ${family[g.root_skill].home}`), el("p", "मुलाला रागावू नका. चुकणे हा शिकण्याचा भाग आहे."));
      d.classList.add("slip");
      return d;
    }));
    return [button("Print the slips", async () => print()), ...slips];
  },
  async schools() {
    const waiting = card(el("p", "Building four simulated schools…"));
    $("#more").replaceChildren(waiting);
    const list = await (await fetch("/demo/schools")).json();
    const total = {};
    list.forEach((s) => s.groups.forEach((g) => (total[g.skill.en] = (total[g.skill.en] || 0) + g.children)));
    const most = Math.max(...Object.values(total), 1);
    return [card(el("h2", "Block view (all schools and children are SIMULATED)"),
      ...Object.entries(total).sort((a, b) => b[1] - a[1]).flatMap(([name, n]) => {
        const bar = el("div", null, "bar"); bar.style.width = (100 * n) / most + "%";
        return [el("div", `${name}: ${n} children need help`), bar];
      })),
      ...list.map((s) => card(el("b", `${s.school} · ${s.children} children`),
        ...s.groups.map((g) => el("div", `${g.skill.mr}: ${g.children}`))))];
  },
  async proof() {
    const rows = [["Children who answer consistently", 61, 26], ["Children who answer less predictably", 47, 20]];
    return [card(el("h2", "Does choosing the next question matter?"),
      el("p", "Percent of simulated children whose exact missing step was found after 15 questions."),
      ...rows.flatMap(([name, ours, fixed]) => [el("h2", name), ...[["Our next-question choice", ours, ""], ["Same diagnosis, fixed order", fixed, " alt"]].flatMap(([label, v, cls]) => {
        const bar = el("div", null, "bar" + cls); bar.style.width = v + "%";
        return [el("div", `${label}: ${v}%`), bar];
      })]),
      el("p", "When the tool says “strong evidence”, it was right 92% and 85% of the time for these two groups."),
      el("p", "Honest limits: all of this is simulated, 360 pretend children per group. No real child's accuracy is known. A simple rule with our guessing check names the skill about as often; our gain is the question order, the reason shown and the teacher's plan."),
      el("small", "Reproduce with: python -m padhai.benchmark"))];
  },
  async cost() {
    const inputs = {};
    const out = el("h2");
    const field = (key, label, value) => {
      const input = el("input"); input.type = "number"; input.min = 0; input.value = value; inputs[key] = input;
      const row = el("p", label + " "); row.append(input); input.oninput = work; return row;
    };
    function work() {
      const v = Object.fromEntries(Object.entries(inputs).map(([k, i]) => [k, Number(i.value)]));
      const cost = v.laptops * v.laptop + v.tablets * v.tablet;
      out.textContent = v.children > 0 && v.years > 0
        ? `₹${Math.round(cost / v.children / v.years).toLocaleString("en-IN")} per child per year · ₹${cost.toLocaleString("en-IN")} to buy` : "";
    }
    const box = card(el("h2", "What would one school pay for hardware?"),
      el("p", "Change the numbers to your own quotes. Prices below are assumptions, not quotes. Training, repairs and power are not counted."),
      field("children", "Children in Classes 3 to 5", 60), field("laptops", "Laptops to buy (0 if the school has one)", 1),
      field("laptop", "Price of a laptop ₹", 30000), field("tablets", "Shared tablets to buy", 0),
      field("tablet", "Price of a tablet ₹", 8000), field("years", "Years of use", 3), out);
    work();
    return [box];
  },
  async pilot() {
    const note = el("p"), area = el("div");
    let code;
    const form = async (phase) => {
      const { items: questions } = await teacher(`/v1/pilot/forms/${phase}`);
      const rows = questions.map((q, n) => {
        const d = el("div", `${mr(n + 1)}) ${q.prompt.mr}`, "sheetq"); d.append(el("br"));
        q.options.forEach((o) => { const label = el("label"), r = el("input"); r.type = "radio"; r.name = q.id; r.value = o.id; label.append(r, " " + o.text); d.append(label); });
        return d;
      });
      area.replaceChildren(el("h2", phase === "pre" ? "Test BEFORE practice" : "Test AFTER the teaching weeks"), ...rows, button("Save this test", async () => {
        const answers = Object.fromEntries(questions.map((q) => [q.id, area.querySelector(`input[name="${q.id}"]:checked`)?.value || null]));
        await api("/v1/pilot/submissions", cfg.teacher, { learner_code: code, phase, answers });
        area.replaceChildren(); note.textContent = `${code}: ${phase} test saved.`; await report();
      }));
    };
    const out = el("pre");
    const report = async () => { out.textContent = JSON.stringify(await teacher("/v1/pilot/report"), null, 2); out.style.whiteSpace = "pre-wrap"; };
    const start = button("1. Add a test child and give the BEFORE test", async () => {
      code = (await api("/v1/learners", cfg.teacher, { grade: 4, pilot_arm: "programme" })).learner_code;
      await api(`/v1/learners/${code}/consent`, cfg.teacher, { guardian: "mother", method: "signed_paper_form", notice_version: "v1" });
      note.textContent = `Child ${code}. In a real pilot, consent is signed on paper first.`; await form("pre");
    });
    const after = button("2. Give the AFTER test to the same child", async () => { if (code) await form("post"); else note.textContent = "Do step 1 first."; });
    await report();
    return [card(el("h2", "Measuring real learning gains"), el("p", "Practice run only: this demo erases its data on restart, so do not enter real children. No gain has been measured yet."), start, " ", after, note, area, el("h2", "Report"), out)];
  },
  async record() {
    const { recorded } = await extras();
    const ids = ["m_add_carry_p1", "m_add_carry_p2", "m_place_value_p1", "m_place_value_p3"];
    const sheet = (await extras()).sheet.map((q) => q.id);
    const { family } = await extras();
    const skillIds = [...new Set([...ids, ...sheet].map((id) => items[id].skill))];
    const text = Object.fromEntries([...ids, ...sheet].map((id) => [id, items[id].prompt.mr]));
    skillIds.forEach((s) => (text["hint_" + s] = "Hint: " + family[s].hint));
    text.praise = "शाब्बास!";
    return [card(el("p", "Record on the laptop. “Listen” on the child screen then plays your voice. To put your voice in the phone file, run make_phone.bat afterwards."), ...Object.keys(text).map((id) => {
      let recorder;
      const row = el("p", `${text[id]} ${recorded.includes(id) ? "✅ " : ""}`);
      row.append(button("● Record", async (b) => {
        if (recorder?.state === "recording") return recorder.stop();
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const chunks = [];
        recorder = new MediaRecorder(stream, { mimeType: "audio/webm", audioBitsPerSecond: 48000 });
        recorder.ondataavailable = (e) => chunks.push(e.data);
        recorder.onstop = async () => {
          stream.getTracks().forEach((t) => t.stop());
          const reply = await post("/demo/audio/" + id, new Blob(chunks), "audio/webm");
          b.textContent = reply.ok ? "✅ saved, record again" : "Could not save";
        };
        recorder.start();
        b.textContent = "■ Stop";
      }, ""));
      return row;
    }))];
  },
};

async function render() {
  if (!pages[view] || !cfg || !items) return;
  const name = view;
  const content = await pages[name]();
  if (view === name) $("#more").replaceChildren(...content);
}
window.addEventListener("view", () => { $("#more").replaceChildren(); render().catch(fail); });
