// Field camera: take a photo with location, keep it on the phone, upload when there is a connection.
const $ = s => document.querySelector(s);
const store = {
  get(k, d) { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private window */ } },
};
const token = () => { try { return localStorage.getItem("token") || ""; } catch (e) { return ""; } };

const WHY = {
  no_gps: "photo में location नहीं है। इसे ✕ से हटाएँ, location Allow करें और दोबारा लें",
  duplicate: "यही photo पहले भेजी जा चुकी है",
  bad_image: "सिर्फ़ JPG या PNG photo भेज सकते हैं",
  too_large: "photo 8 MB से बड़ी है",
  forbidden: "ये project आपकी पंचायत का नहीं है",
};
let me = null, photo = null, fix = null, stream = null, sending = false;

// ---- queue in IndexedDB (survives closing the app)
const dbp = new Promise((ok, no) => {
  const r = indexedDB.open("field-queue", 1);
  r.onupgradeneeded = () => r.result.createObjectStore("q", { keyPath: "id", autoIncrement: true });
  r.onsuccess = () => ok(r.result);
  r.onerror = () => no(r.error);
});
async function tx(mode, fn) {
  const t = (await dbp).transaction("q", mode), req = fn(t.objectStore("q"));
  return new Promise((ok, no) => { t.oncomplete = () => ok(req.result); t.onerror = t.onabort = () => no(t.error); });
}
const all = () => tx("readonly", s => s.getAll());
const put = x => tx("readwrite", s => s.put(x));
const del = id => tx("readwrite", s => s.delete(id));

async function render() {
  const items = (await all()).filter(x => me && x.user === me.phone);
  $("#count").textContent = items.length;
  $("#queue").replaceChildren(...items.map(x => {
    const row = document.createElement("div"), img = document.createElement("img"), text = document.createElement("div"), rm = document.createElement("button");
    row.className = "item";
    img.src = URL.createObjectURL(x.blob);
    img.onload = () => URL.revokeObjectURL(img.src);
    img.alt = "";
    text.style.flex = "1";
    text.textContent = `${x.name} · ${x.progress}% · ${new Date(x.at * 1000).toLocaleString()} · ${x.error ? "नहीं भेजी: " + (WHY[x.error] || x.error) : "waiting"}`;
    rm.className = "btn alt";
    rm.textContent = "✕";
    rm.setAttribute("aria-label", "Delete");
    rm.onclick = async () => { if (confirm("ये photo हटा दें?")) { await del(x.id); render(); } };
    row.append(img, text, rm);
    return row;
  }));
}

async function flush(retry) {
  if (sending || !me || !navigator.onLine) return;
  sending = true;
  let sent = 0, note = "";
  try {
    for (const x of (await all()).filter(i => i.user === me.phone && (retry || !i.error))) {
      const body = new FormData();
      body.append("file", x.blob, "field.jpg");
      body.append("progress", x.progress);
      body.append("captured_at", x.at);
      if (x.lat != null) { body.append("lat", x.lat); body.append("lon", x.lon); }
      const res = await fetch(`/api/projects/${x.pid}/photos`, { method: "POST", headers: { Authorization: "Bearer " + token() }, body });
      if (res.ok || res.status === 409) {  // 409: the server already has this exact photo
        const r = res.ok ? await res.json() : null;
        await del(x.id);
        sent++;
        if (r) note = r.geo_ok ? "inside geofence" : `outside geofence (${Math.round(r.dist_m)} m)`;
      } else if (res.status === 401) { note = "Login दोबारा करें (Dashboard पर). Photos सुरक्षित हैं।"; break; }
      else if (res.status === 429 || res.status >= 500) { note = "Server busy. बाद में अपने आप भेजेंगे।"; break; }
      else { x.error = (await res.json().catch(() => ({}))).detail || res.status; await put(x); }
    }
  } catch (e) {
    note = "Connection नहीं है। Photos phone में सुरक्षित हैं।";
  }
  sending = false;
  if (sent || note) $("#msg").textContent = (sent ? `${sent} photo भेजी गई। ` : "") + note;
  render();
}

// ---- camera, file and location
function locate() {
  fix = null;
  if (!navigator.geolocation || !isSecureContext) { $("#gps").textContent = "Location के लिए https या localhost चाहिए। GPS वाली file चुनें।"; return; }
  $("#gps").textContent = "Location ढूँढ रहे हैं…";
  navigator.geolocation.getCurrentPosition(p => {
    fix = { lat: p.coords.latitude, lon: p.coords.longitude };
    $("#gps").textContent = `Location: ${fix.lat.toFixed(5)}, ${fix.lon.toFixed(5)} (±${Math.round(p.coords.accuracy)} m)`;
  }, () => { $("#gps").textContent = "Location नहीं मिली। Browser में location Allow करें।"; }, { enableHighAccuracy: true, timeout: 20000, maximumAge: 0 });
}
function show(blob) {
  photo = { blob, at: Date.now() / 1000 };
  URL.revokeObjectURL($("#shot").src);
  $("#shot").src = URL.createObjectURL(blob);
  $("#shot").hidden = false;
}
function stopCamera() {
  if (stream) stream.getTracks().forEach(t => t.stop());
  stream = null;
  $("#video").hidden = $("#snap").hidden = true;
}
$("#open").onclick = async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "environment", width: { ideal: 1920 } }, audio: false });
  } catch (e) {
    $("#msg").textContent = "Camera नहीं खुला (https/localhost और permission चाहिए)। 'Phone camera / file' दबाएँ।";
    return;
  }
  $("#video").srcObject = stream;
  $("#video").hidden = $("#snap").hidden = false;
  $("#shot").hidden = true;
  locate();
};
$("#snap").onclick = () => {
  const v = $("#video"), c = document.createElement("canvas");
  if (!v.videoWidth) return;
  c.width = v.videoWidth;
  c.height = v.videoHeight;
  c.getContext("2d").drawImage(v, 0, 0);
  c.toBlob(b => { show(b); stopCamera(); }, "image/jpeg", 0.85);
};
$("#file").onchange = e => {
  const f = e.target.files[0];
  if (!f) return;
  stopCamera();
  show(f);
  photo.at = Math.min(photo.at, f.lastModified / 1000);
  locate();  // used only if the file itself has no GPS tag
  e.target.value = "";
};
$("#save").onclick = async () => {
  const p = store.get("fieldProjects", []).find(x => x.id === +$("#project").value), n = $("#progress").value;
  if (!photo || !p || n === "" || n < 0 || n > 100) { $("#msg").textContent = "Project, photo और 0-100 progress तीनों चाहिए।"; return; }
  try {
    await put({ user: me.phone, pid: p.id, name: p.name, blob: photo.blob, at: photo.at, progress: Math.round(+n), lat: fix?.lat, lon: fix?.lon });
  } catch (e) {
    $("#msg").textContent = "Phone में जगह नहीं है, photo सहेजी नहीं गई।";
    return;
  }
  photo = null;
  $("#shot").hidden = true;
  $("#msg").textContent = "Phone में सहेजी गई।";
  await render();
  flush();
};
$("#sync").onclick = () => flush(true);
addEventListener("online", () => start());
addEventListener("offline", () => start());
addEventListener("pagehide", stopCamera);

async function start() {
  let online = true;
  try {
    const u = await (await fetch("/api/me", { headers: { Authorization: "Bearer " + token() } })).json();
    me = u.role === "admin" || u.role === "engineer" ? u : null;
    store.set("fieldMe", me);
    if (me) {
      const list = await (await fetch("/api/projects")).json();
      store.set("fieldProjects", list.filter(p => me.panchayat_id == null || p.panchayat_id === me.panchayat_id)
        .map(p => ({ id: p.id, name: p.name, village: p.village })));
    }
  } catch (e) {
    online = false;
    me = token() ? store.get("fieldMe", null) : null;
  }
  const chosen = $("#project").value;
  $("#project").replaceChildren(...store.get("fieldProjects", []).map(p => new Option(`${p.name} · ${p.village}`, p.id)));
  if (chosen) $("#project").value = chosen;
  $("#form").hidden = !me;
  $("#status").textContent = !me ? "पहले Dashboard पर Engineer या Admin से Log in करें, फिर यहाँ आएँ।"
    : `${online ? "Online" : "Offline: photos phone में रहेंगी"} · ${me.role} · ${me.phone}`;
  await render();
  flush();
}
if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js");
start();
