"""Quick E2E test – starts the server, sends 3 different emails, prints responses."""

import subprocess, sys, time, atexit, signal, os
import httpx

BASE = "http://localhost:8000/api/v1"

# ── Start the server as a child process ──────────────────────
print("Starting server …")
server = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"],
    stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    preexec_fn=os.setsid,
)
atexit.register(lambda: os.killpg(os.getpgid(server.pid), signal.SIGTERM))

# Wait for readiness
for attempt in range(40):
    time.sleep(1)
    try:
        r = httpx.get(f"{BASE}/health", timeout=3)
        if r.status_code == 200:
            print(f"Server ready (attempt {attempt + 1})")
            break
    except Exception:
        pass
else:
    print("Server did not start in time"); sys.exit(1)

# ── Test emails ──────────────────────────────────────────────
emails = [
    {
        "sender": "alice@example.com",
        "subject": "Charged twice for my subscription",
        "body": "Hi, I noticed my credit card was charged twice for the same subscription this month. Can you help me get a refund for the duplicate charge?",
    },
    {
        "sender": "bob@example.com",
        "subject": "Cannot log in to my account",
        "body": "Hello, I have been unable to log in to my account for the past 2 days. I tried resetting my password but never received the email. Please help!",
    },
    {
        "sender": "carol@example.com",
        "subject": "How do I add team members?",
        "body": "Hi there, I just upgraded to the Professional plan. How do I invite my team and assign roles? Thanks!",
    },
]

for i, email in enumerate(emails, 1):
    print(f"\n{'='*60}")
    print(f"TEST {i}: {email['subject']}")
    print(f"{'='*60}")
    try:
        resp = httpx.post(f"{BASE}/process-email", json=email, timeout=120)
        data = resp.json()
        print(f"  Category:  {data.get('category')}")
        print(f"  Sentiment: {data.get('sentiment')}")
        print(f"  Priority:  {data.get('priority')}")
        print(f"  Review:    {data.get('requires_human_review')}")
        print(f"  Follow-up: {data.get('follow_up_scheduled')}")
        print(f"  Status:    {data.get('status')}")
        reply = data.get('reply_body', '')
        print(f"  Reply ({len(reply)} chars):")
        print(f"  {reply[:500]}")
    except Exception as e:
        print(f"  ERROR: {e}")

print(f"\n{'='*60}")
print("ALL TESTS COMPLETE")

# Kill the server
os.killpg(os.getpgid(server.pid), signal.SIGTERM)
