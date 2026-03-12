/* ────────────────────────────────────────────────────────────
   Inbox page – inbox.js
   ──────────────────────────────────────────────────────────── */

const API = "/api/v1";

// ── DOM refs ────────────────────────────────────────────────
const inboxBody   = document.getElementById("inbox-body");
const emptyState  = document.getElementById("empty-state");
const statTotal   = document.getElementById("stat-total");
const statReview  = document.getElementById("stat-review");
const statFollows = document.getElementById("stat-followups");

// Modal refs
const overlay     = document.getElementById("modal-overlay");
const modal       = document.getElementById("modal");
const modalClose  = document.getElementById("modal-close");
const mSubject    = document.getElementById("modal-subject");
const mFrom       = document.getElementById("modal-from");
const mMeta       = document.getElementById("modal-meta");
const mBody       = document.getElementById("modal-body");
const mReply      = document.getElementById("modal-reply");
const mExtras     = document.getElementById("modal-extras");

// ── Load data ───────────────────────────────────────────────
async function loadInbox() {
  try {
    const [emailsRes, reviewRes, followRes] = await Promise.all([
      fetch(`${API}/emails`),
      fetch(`${API}/review-queue`),
      fetch(`${API}/follow-ups`),
    ]);

    const emailsData = await emailsRes.json();
    const reviewData = await reviewRes.json();
    const followData = await followRes.json();

    // Stats
    statTotal.textContent   = emailsData.total;
    statReview.textContent  = reviewData.length;
    statFollows.textContent = followData.length;

    // Render table
    renderTable(emailsData.emails || []);
  } catch (err) {
    console.error("Failed to load inbox:", err);
  }
}

// ── Render table ────────────────────────────────────────────
function renderTable(emails) {
  inboxBody.innerHTML = "";

  if (emails.length === 0) {
    emptyState.style.display = "block";
    return;
  }
  emptyState.style.display = "none";

  emails.forEach((record) => {
    const agent = record.agent_response || {};
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="inbox-sender">${escHtml(record.sender)}</td>
      <td class="inbox-subject">${escHtml(record.subject)}</td>
      <td>${badge(agent.category)}</td>
      <td>${badge(agent.sentiment)}</td>
      <td>${badge(agent.priority)}</td>
      <td>${badge(agent.status)}</td>
      <td class="inbox-time">${formatTime(record.processed_at)}</td>
    `;
    tr.addEventListener("click", () => openModal(record));
    inboxBody.appendChild(tr);
  });
}

// ── Modal ───────────────────────────────────────────────────
function openModal(record) {
  const agent = record.agent_response || {};

  mSubject.textContent = record.subject;
  mFrom.textContent    = `From: ${record.sender}  •  ${formatTime(record.processed_at)}`;
  mBody.textContent    = record.body;
  mReply.textContent   = agent.reply_body || "(no reply)";

  // Meta badges
  mMeta.innerHTML = "";
  addBadge(mMeta, "Category", agent.category);
  addBadge(mMeta, "Sentiment", agent.sentiment);
  addBadge(mMeta, "Priority", agent.priority);
  addBadge(mMeta, "Status", agent.status);

  // Extras
  const extras = [];
  if (agent.requires_human_review) extras.push("⚠️ Flagged for human review");
  if (agent.follow_up_scheduled)   extras.push("📅 Follow-up scheduled");
  extras.push(`🆔 ${record.email_id}`);
  mExtras.innerHTML = extras.join("<br>");

  overlay.classList.add("visible");
}

function closeModal() {
  overlay.classList.remove("visible");
}

modalClose.addEventListener("click", closeModal);
overlay.addEventListener("click", (e) => {
  if (e.target === overlay) closeModal();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeModal();
});

// ── Helpers ─────────────────────────────────────────────────
function badge(value) {
  if (!value) return '<span class="badge" style="opacity:.4">—</span>';
  return `<span class="badge badge-${value}">${value}</span>`;
}

function addBadge(container, label, value) {
  if (!value) return;
  const el = document.createElement("span");
  el.className = `badge badge-${value}`;
  el.textContent = `${label}: ${value}`;
  container.appendChild(el);
}

function formatTime(iso) {
  if (!iso) return "—";
  const d = new Date(iso);
  return d.toLocaleString("en-US", {
    month: "short", day: "numeric",
    hour: "2-digit", minute: "2-digit",
  });
}

function escHtml(str) {
  const div = document.createElement("div");
  div.textContent = str;
  return div.innerHTML;
}

// ── Auto-refresh every 10s ──────────────────────────────────
loadInbox();
setInterval(loadInbox, 10_000);
