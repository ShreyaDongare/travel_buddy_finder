// Travel Buddy Finder - frontend logic

const $ = (id) => document.getElementById(id);

async function postJSON(url, body = {}) {
  const res = await fetch(url, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  return res.json();
}

// ── toast ────────────────────────────────────────────────────────
function toast(msg, type = "success") {
  const t = document.createElement("div");
  t.textContent = msg;
  t.style.cssText = `position:fixed;bottom:2rem;right:2rem;z-index:9999;padding:.85rem 1.5rem;
    border-radius:12px;font-weight:700;font-size:.88rem;max-width:320px;color:#0e0c1a;
    background:${type === "success" ? "rgba(0,212,170,.95)" : "rgba(255,92,92,.95)"};
    box-shadow:0 8px 32px rgba(0,0,0,.4);transition:opacity .3s`;
  document.body.appendChild(t);
  setTimeout(() => { t.style.opacity = "0"; setTimeout(() => t.remove(), 300); }, 3500);
}

// ── buddy request ────────────────────────────────────────────────
async function sendRequest(userId, btn) {
  const original = btn.innerHTML;
  btn.disabled = true;
  btn.innerHTML = "Sending...";
  try {
    const d = await postJSON(`/api/send-request/${userId}`);
    if (d.ok) {
      btn.innerHTML = "✓ Request Sent";
      toast(d.msg);
      if (d.ai_intro && $("ai-intro-box")) {
        $("ai-intro-text").textContent = d.ai_intro;
        $("ai-intro-box").style.display = "block";
      }
    } else {
      btn.disabled = false;
      btn.innerHTML = original;
      toast(d.msg, "error");
    }
  } catch {
    btn.disabled = false;
    btn.innerHTML = original;
    toast("Something went wrong.", "error");
  }
}

// ── AI assistant ─────────────────────────────────────────────────
async function runAi(payload) {
  const resp = $("ai-resp"), loader = $("ai-loader");
  if (!resp) return;
  loader.classList.add("active");
  resp.style.display = "none";
  try {
    const d = await postJSON("/api/ai-advice", payload);
    resp.textContent = d.response || "No response.";
  } catch {
    resp.textContent = "AI unavailable. Please try again.";
  }
  resp.style.display = "block";
  loader.classList.remove("active");
}

const getAiAdvice = (type) => runAi({ type });

function askCustomQuestion() {
  const input = $("ai-question");
  if (!input || !input.value.trim()) return;
  runAi({ type: "custom", question: input.value.trim() });
  input.value = "";
}

async function generateItinerary() {
  const out = $("itin-output"), btn = $("itin-btn");
  const days = parseInt($("itin-days")?.value || "5", 10);
  btn.disabled = true;
  btn.textContent = "Generating...";
  out.textContent = "Creating your itinerary with AI...";
  try {
    const d = await postJSON("/api/generate-itinerary", { days });
    out.textContent = d.itinerary || "Could not generate.";
  } catch {
    out.textContent = "AI unavailable. Please try again.";
  }
  btn.disabled = false;
  btn.textContent = "✦ Generate with AI";
}

async function generateSummary() {
  const btn = $("summary-btn");
  btn.disabled = true;
  btn.textContent = "Generating...";
  try {
    const d = await postJSON("/api/ai-profile-summary");
    if (d.ok && d.summary) {
      $("ai-summary-text").textContent = d.summary;
      $("ai-summary-box").style.display = "block";
      toast("AI profile bio generated!");
    } else {
      toast("AI is unavailable right now.", "error");
    }
  } catch {
    toast("AI error.", "error");
  }
  btn.disabled = false;
  btn.textContent = "✦ AI Profile Bio";
}

// ── budget display (profile form) ────────────────────────────────
function updateBudget() {
  const min = $("budget_min"), max = $("budget_max"), out = $("budget_display");
  if (min && max && out) {
    const fmt = (v) => "$" + parseInt(v || 0, 10).toLocaleString();
    out.textContent = `${fmt(min.value)} — ${fmt(max.value)}`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  setTimeout(() => document.querySelectorAll(".flash").forEach((f) => f.remove()), 5000);
  ["budget_min", "budget_max"].forEach((id) => $(id)?.addEventListener("input", updateBudget));
  updateBudget();
  $("ai-question")?.addEventListener("keydown", (e) => { if (e.key === "Enter") askCustomQuestion(); });
});
