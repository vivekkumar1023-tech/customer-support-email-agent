/* ────────────────────────────────────────────────────────────
   Compose page – app.js
   ──────────────────────────────────────────────────────────── */

const API = "/api/v1";

// ── DOM refs ────────────────────────────────────────────────
const form        = document.getElementById("compose-form");
const sendBtn     = document.getElementById("send-btn");
const sendLabel   = document.getElementById("send-label");
const sendSpinner = document.getElementById("send-spinner");
const resultPanel = document.getElementById("result-panel");
const resStatus   = document.getElementById("res-status");
const resMeta     = document.getElementById("res-meta");
const resReply    = document.getElementById("res-reply");
const resExtras   = document.getElementById("res-extras");
const fillBtn     = document.getElementById("fill-sample-btn");

// ── Sample emails ───────────────────────────────────────────
const SAMPLES = [
  {
    sender: "alice@example.com",
    subject: "Cannot log in to my account",
    body: "Hi,\n\nI've been unable to log in to my account since yesterday morning. I tried resetting my password using the 'Forgot Password' link but I never received the reset email. I checked my spam folder too.\n\nCan you please help me regain access?\n\nThanks,\nAlice",
  },
  {
    sender: "bob@example.com",
    subject: "Charged twice for my subscription",
    body: "Hello,\n\nI noticed that I was charged twice this month for my Pro subscription – once on the 3rd and again on the 5th. My invoice numbers are INV-2026-1041 and INV-2026-1042.\n\nPlease refund the duplicate charge as soon as possible.\n\nRegards,\nBob",
  },
  {
    sender: "carol@example.com",
    subject: "URGENT: Data loss after latest update",
    body: "I am extremely frustrated. After the latest app update, all of my saved projects have disappeared. This has cost me hours of work and I need this resolved IMMEDIATELY.\n\nIf this cannot be fixed I want a full refund and to cancel my account.\n\nCarol",
  },
  {
    sender: "dave@example.com",
    subject: "How do I enable two-factor authentication?",
    body: "Hi there,\n\nI'd like to set up 2FA on my account for extra security. Could you walk me through the steps?\n\nThanks!",
  },
  {
    sender: "eve@example.com",
    subject: "Feedback on the new dashboard",
    body: "Hey team,\n\nJust wanted to say the new dashboard redesign looks great! The charts load much faster now. One small suggestion: it would be nice to have a dark mode option.\n\nKeep up the good work!\nEve",
  },
];

let sampleIdx = 0;

// ── Fill sample ─────────────────────────────────────────────
fillBtn.addEventListener("click", () => {
  const s = SAMPLES[sampleIdx % SAMPLES.length];
  document.getElementById("sender").value  = s.sender;
  document.getElementById("subject").value = s.subject;
  document.getElementById("body").value    = s.body;
  sampleIdx++;
});

// ── Submit form ─────────────────────────────────────────────
form.addEventListener("submit", async (e) => {
  e.preventDefault();
  setLoading(true);
  resultPanel.classList.remove("visible");

  const payload = {
    sender:  document.getElementById("sender").value.trim(),
    subject: document.getElementById("subject").value.trim(),
    body:    document.getElementById("body").value.trim(),
  };

  try {
    const resp = await fetch(`${API}/process-email`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!resp.ok) {
      const err = await resp.json().catch(() => ({}));
      throw new Error(err.detail || `HTTP ${resp.status}`);
    }

    const data = await resp.json();
    renderResult(data);
  } catch (err) {
    alert("Error: " + err.message);
  } finally {
    setLoading(false);
  }
});

// ── Render result ───────────────────────────────────────────
function renderResult(data) {
  resultPanel.classList.add("visible");

  // Status badge
  resStatus.textContent = data.status;
  resStatus.className = `badge badge-${data.status}`;

  // Meta badges
  resMeta.innerHTML = "";
  addBadge(resMeta, "Category", data.category);
  addBadge(resMeta, "Sentiment", data.sentiment);
  addBadge(resMeta, "Priority", data.priority);

  // Reply body
  resReply.textContent = data.reply_body || "(no reply generated)";

  // Extra info
  const extras = [];
  if (data.requires_human_review) extras.push("⚠️ Flagged for human review");
  if (data.follow_up_scheduled)   extras.push("📅 Follow-up scheduled");
  extras.push(`🆔 ${data.email_id}`);
  resExtras.innerHTML = extras.join("<br>");
}

function addBadge(container, label, value) {
  if (!value) return;
  const el = document.createElement("span");
  el.className = `badge badge-${value}`;
  el.textContent = `${label}: ${value}`;
  container.appendChild(el);
}

// ── Loading state ───────────────────────────────────────────
function setLoading(on) {
  sendBtn.disabled       = on;
  sendLabel.style.display   = on ? "none"         : "inline";
  sendSpinner.style.display = on ? "inline-block"  : "none";
}
