// Audit Sahayak: help bot. No API key, no backend change.
(function () {
  const K = (keys, text) => ({ keys: keys.split("|"), text });
  const faq = [
    K("kya kya|feature|features|menu|क्या क्या", "Is dashboard mein:\n• Projects ka map (Map / Satellite)\n• Risk alerts\n• Contractors, Trends & delays, Panchayats\n• Shikayat aur tracking\n• Citizen audit\n• Bills, funds aur CSV import\n• 📷 Field photo (geofence ke saath)\n• Audit ledger, PDF aur QR\n• Staff accounts"),
    K("kya hai|what is|about|purpose|kis liye|project ke baare", "Ye Panchayat Fund & Infrastructure Audit dashboard hai. Isme public kaamon ka sanctioned aur kharch hua paisa, progress aur geo-tagged photos dekhe ja sakte hain."),
    K("login|log in|otp|sign in|लॉगिन", "Upar Log in dabayein, mobile number aur OTP daalein. Staff apne password se login karte hain. Na ho to number jaanchein, Ctrl + F5 dabayein aur error Admin ko batayein."),
    K("shikayat|complaint|complain|शिकायत", "Project se judi shikayat dashboard mein darj kar sakte hain. Uski sthiti Track complaint tab mein dekhein."),
    K("track|status|sthiti", "Track complaint tab kholein aur apni shikayat ki details daalein."),
    K("photo|camera|field|foto|फोटो", "Login karein, 📷 Field kholein, camera kholkar photo lein. Location dikhne ke baad hi Save photo dabayein."),
    K("location|gps|no_gps|लोकेशन", "Address bar ke location icon se Allow karein, phir Ctrl + F5 dabayein. Windows mein Settings → Privacy & security → Location ON rakhein."),
    K("geofence|outside|inside", "Geofence project site ke aas-paas ka tay daayra hai. Outside geofence ka matlab photo site se door li gayi hai."),
    K("offline|internet|network", "Internet band ho to photo phone mein rehti hai aur connection aate hi upload hoti hai."),
    K("risk|flag|alert|जोखिम", "Risk flags un projects ki taraf dhyan dilate hain jinhe jaanchna chahiye. Risk alerts tab mein dekhein. Flag apne aap mein galti ka saboot nahi hai."),
    K("ledger|hash|tamper", "Audit ledger kaamon ka record hai. Har entry pichli entry ke hash se judi hai, isliye baad mein badlav pakda ja sakta hai."),
    K("contractor|thekedar|ठेकेदार", "Contractors tab mein thekedaron ki jaankari dekhein."),
    K("delay|late|trend|der", "Trends & delays tab mein der se chal rahe kaam aur rujhaan dekhein."),
    K("panchayat|पंचायत", "Upar All panchayats wali list se panchayat chunein, ya Panchayats tab kholein."),
    K("staff|password|account", "Staff account ke liye Admin se login karke Staff tab kholein. Staff sirf apni panchayat mein badlav kar sakta hai."),
    K("pdf|qr|report|download|रिपोर्ट", "Project ki details kholein. Wahan PDF aur QR ke option hain."),
    K("hindi|english|language|bhasha|भाषा", "Upar हिंदी / English button se bhasha badlein."),
    K("dark|light|theme|mix", "Upar Light, Mix ya Dark button se theme badlein."),
    K("mobile number|privacy|suraksha", "Bina login ke mobile number ke sirf aakhri 4 ank dikhte hain.")
  ];
  const stats = [["sanction|manjoor|budget", "Sanctioned"], ["spent|kharch|kharcha", "Spent"], ["billed|bill", "Billed"],
    ["progress|kitna kaam", "Avg. progress"], ["kitne risk|total risk", "Risk flags"], ["kitni shikayat|open complaint", "Open complaints"],
    ["kitne photo|kitni photo", "Geo-tagged photos"], ["kitne late|late project", "Late projects"], ["kitne project|total project", "Projects"]];
  const has = (q, k) => k.length > 3 ? q.includes(k) : (" " + q + " ").includes(" " + k + " ");

  function kpi(label) {
    const el = [...document.querySelectorAll("body *")].find(e => !e.closest("#hb") && !e.children.length &&
      e.textContent.trim() === label && /\d/.test(e.previousElementSibling?.textContent || ""));
    return el ? label + ": " + el.previousElementSibling.textContent.trim() + " (dashboard par abhi yahi dikh raha hai)" : null;
  }

  async function projects(q) {
    const res = await fetch("/api/projects", { credentials: "same-origin" });
    if (!res.ok) return null;
    const data = await res.json();
    const list = Array.isArray(data) ? data : data.projects || data.items || [];
    const skip = ["project", "projects", "batao", "dikhao", "wala", "baare", "mein", "kaun", "hain"];
    const words = q.split(" ").filter(w => w.length > 3 && !skip.includes(w));
    const names = list.map(p => p.name || p.title).filter(Boolean);
    const hits = names.filter(n => words.some(w => n.toLowerCase().includes(w)));
    if (hits.length) return "Ye projects mile:\n• " + hits.slice(0, 6).join("\n• ");
    if (/list|sabhi|saare|all project/.test(q) && names.length) return "Projects:\n• " + names.join("\n• ");
    return null;
  }

  async function answer(text) {
    const q = text.toLowerCase().replace(/[?!.,]+/g, " ").replace(/\s+/g, " ").trim();
    if (/^(hi+|hy+|he+y+|hello|namaste|नमस्ते)( |$)/.test(q) && q.split(" ").length < 3) return "Namaste! Is project ke baare mein kya jaanna hai?";
    if (/thank|dhanyavad|shukriya/.test(q)) return "Aapka swagat hai!";
    const s = stats.find(([keys]) => keys.split("|").some(k => has(q, k)));
    if (s) { const v = kpi(s[1]); if (v) return v; }
    let best = null, top = 0;
    for (const f of faq) {
      const score = f.keys.filter(k => has(q, k)).reduce((n, k) => n + k.length, 0);
      if (score > top) { top = score; best = f; }
    }
    if (best) return best.text;
    try { const p = await projects(q); if (p) return p; } catch (e) {}
    return "Ye sawal main abhi nahi samajh paya. Neeche se koi sawal chunein, ya login, photo, shikayat, risk jaisa shabd likhein.";
  }

  const icon = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16v12H10l-5 4v-4H4z"/><path d="M8.5 10l2.5 2.5 4.5-5"/></svg>';
  const style = document.createElement("style");
  style.textContent = `
  #hb-btn{position:fixed;right:20px;bottom:calc(20px + env(safe-area-inset-bottom,0px));z-index:5000;display:flex;gap:10px;align-items:center;padding:13px 20px;border:0;border-radius:32px;background:#ffab45;color:#14100a;font:600 15px system-ui;cursor:pointer;box-shadow:0 8px 24px #0006}
  #hb{position:fixed;right:20px;bottom:calc(84px + env(safe-area-inset-bottom,0px));z-index:5000;width:min(370px,calc(100vw - 40px));height:min(540px,calc(100vh - 110px));display:flex;flex-direction:column;overflow:hidden;background:#0f1a2e;color:#e8eefc;border:1px solid #2a3a58;border-radius:16px;font:14px/1.55 system-ui;box-shadow:0 16px 48px #0008}
  #hb[hidden]{display:none}
  #hb header{display:flex;gap:10px;align-items:center;padding:12px 14px;border-bottom:1px solid #2a3a58;color:#ffab45}
  #hb header div{flex:1;color:#e8eefc;font-weight:700}
  #hb header small{display:block;color:#9fb0cd;font-weight:400}
  #hb header button{background:none;border:0;color:#9fb0cd;font-size:22px;cursor:pointer}
  #hb-log{flex:1;overflow-y:auto;padding:14px}
  #hb-log p{margin:0 auto 10px 0;width:fit-content;max-width:88%;padding:9px 12px;border-radius:4px 14px 14px 14px;background:#1b2945;white-space:pre-wrap}
  #hb-log p.me{margin:0 0 10px auto;border-radius:14px 4px 14px 14px;background:#ffab45;color:#14100a}
  #hb-chips{display:flex;gap:6px;overflow-x:auto;padding:0 12px 8px;flex:none}
  #hb-chips button{white-space:nowrap;padding:6px 11px;border:1px solid #3a4d72;border-radius:16px;background:none;color:#cfdbf2;cursor:pointer}
  #hb form{display:flex;gap:8px;padding:10px 12px;border-top:1px solid #2a3a58}
  #hb input{flex:1;min-width:0;padding:10px 12px;border:1px solid #3a4d72;border-radius:10px;background:#0a1222;color:#e8eefc;font:16px system-ui}
  #hb form button{border:0;border-radius:10px;padding:0 16px;background:#ffab45;color:#14100a;font-weight:600;cursor:pointer}`;
  document.head.appendChild(style);

  const chips = ["Isme kya kya hai?", "Login kaise karein?", "Photo kaise lein?", "Shikayat kaise karein?", "Total kharch kitna hai?", "Risk flag kya hai?"];
  document.body.insertAdjacentHTML("beforeend",
    '<button id="hb-btn" type="button" aria-expanded="false">' + icon + 'Audit Sahayak</button>' +
    '<div id="hb" role="dialog" aria-label="Audit Sahayak" hidden><header>' + icon + '<div>Audit Sahayak<small>Dashboard se judi madad</small></div><button type="button" aria-label="Band karein">×</button></header>' +
    '<div id="hb-log" aria-live="polite"></div><div id="hb-chips">' + chips.map(c => '<button type="button">' + c + "</button>").join("") +
    '</div><form><input aria-label="Apna sawal" placeholder="Apna sawal likhein" maxlength="200"><button>Bhejein</button></form></div>');

  const box = document.getElementById("hb"), btn = document.getElementById("hb-btn");
  const log = document.getElementById("hb-log"), input = box.querySelector("input");
  function say(text, me) {
    const p = document.createElement("p");
    p.textContent = text;
    if (me) p.className = "me";
    log.appendChild(p);
    log.scrollTop = log.scrollHeight;
  }
  async function ask(text) { say(text, true); say(await answer(text)); }
  function toggle(open) { box.hidden = !open; btn.setAttribute("aria-expanded", open); if (open) input.focus(); }
  say("Namaste! Main Audit Sahayak hoon. Sawal likhein ya neeche se chunein.");
  btn.onclick = () => toggle(box.hidden);
  box.querySelector("header button").onclick = () => toggle(false);
  box.addEventListener("keydown", e => { if (e.key === "Escape") toggle(false); });
  document.getElementById("hb-chips").onclick = e => { if (e.target.tagName === "BUTTON") ask(e.target.textContent); };
  box.querySelector("form").onsubmit = e => {
    e.preventDefault();
    const text = input.value.trim();
    if (text) { input.value = ""; ask(text); }
  };
})();
