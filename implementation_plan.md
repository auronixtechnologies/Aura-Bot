# College AI — Full Product Vision & Roadmap

## What This Actually Is

You are building a **White-Label AI Infrastructure Layer** for educational institutions. Think of it like Intercom or Zendesk — but for colleges — where the college never has to build or host anything. They just plug in a script tag and your platform handles everything: AI chat, knowledge retrieval, analytics, and student engagement.

---

## 🧩 The Embedding Strategy — How Colleges Add This to Their Site

This is the most important architectural decision. There are two standard industry approaches:

### Option A: Script Tag Embed (Recommended — like Intercom/HubSpot)
The college pastes **one line** into their existing website's `<body>` tag:

```html
<script src="https://cdn.collegeai.com/widget.js" data-tenant="swehg"></script>
```

This single script:
1. Detects the `data-tenant` attribute (their unique ID/subdomain).
2. Fetches their chatbot config from your API (`/api/widget/swehg/config`).
3. Injects a floating chat bubble into the bottom-right corner of their page.
4. All conversation data flows to your secured backend — the college hosts **nothing**.

**What you need to build for this:**
- A **CDN-hosted widget bundle** (`widget.js`) — a tiny, self-contained React/Preact app.
- A public, unauthenticated **Widget Config API** endpoint that returns only the safe, public config for that tenant.
- An **iFrame** or **Shadow DOM** to isolate your widget's CSS from the college's existing styles.

### Option B: Dedicated Subdomain Portal (Already Built!)
This is what you have now — `swehg.collegeai.com`. Students can visit this directly as a standalone support page. This is valuable as a **fallback** and **standalone portal** option.

> **The ideal product offers both.** The embed widget for their main site + a dedicated portal URL.

---

## 🚀 Ideas to Make This a Real Software Product

### Core Platform Features (Phase 4 & 5)

#### 1. RAG-Powered Knowledge Base Engine
- **Document Ingestion Pipeline**: College admin uploads PDFs, DOCX, CSVs (syllabi, handbooks, FAQs, fee structures).
- **Chunking & Embedding**: Parse docs → chunk → embed using OpenAI `text-embedding-3-small` → store in `pgvector`.
- **Retrieval at Query Time**: User asks a question → embed query → cosine similarity search in pgvector → inject top-K chunks into LLM prompt.
- **Source Citation**: The chatbot shows *"Answer derived from: Student Handbook, Page 12"* — building trust.

#### 2. Conversation Analytics Dashboard
Every college admin should see **real data**, not just a chatbot:
- 📊 **Question Heatmap**: What topics are students asking most? (Admissions? Fee? Exams?)
- 📈 **Resolution Rate**: % of conversations resolved without human escalation.
- 🔥 **Unanswered Questions Log**: Questions the bot couldn't answer → prompts the admin to add that content to the KB.
- ⏱️ **Peak Hours Chart**: When do students ask the most questions?

This is the feature that **makes colleges renew their subscription**.

#### 3. Human Escalation / Live Handoff
When the bot says "I don't know," instead of a dead end:
- A **"Talk to a Human"** button escalates to a college staff member.
- Staff get an email/Slack notification with the full conversation context.
- Staff reply from a simple dashboard — the student sees it in the same chat UI.
- **Ticket system** with status tracking (Open / In Progress / Resolved).

#### 4. Multi-Language Support
Indian colleges serve students who speak Hindi, Tamil, Telugu, Kannada, etc. Auto-detect the user's language and respond in kind using the LLM's multilingual capability. This is a massive differentiator.

#### 5. Scheduled Announcements / Broadcast
College admin types: *"Exam schedule released. Click here: [link]"*
- The chatbot proactively shows this as a banner when students open the widget.
- Works as a push notification layer without requiring a mobile app.

#### 6. Bot Personality & Branding Configuration
Each college customizes their bot:
- **Bot Name**: "SWEHG Helper" / "KGiSL Buddy" / "Anna Assistant"
- **Avatar**: Upload a custom icon/mascot.
- **Welcome Message**: "Hi! I'm Buddy. Ask me anything about admissions, fees, or campus life!"
- **Brand Color**: The chat bubble matches the college's primary color.
- **Restricted Topics**: Mark topics as off-limits (e.g., political discussions).

#### 7. Feedback & Rating System
After each conversation:
- Student rates the response: 👍 / 👎
- Thumbs-down triggers the Unanswered Questions log entry.
- Aggregate ratings visible in analytics.

---

### Platform-Level (Super Admin) Features

#### 8. Usage Metering & Subscription Tiers
Track per-tenant consumption:
- **API calls / month** (LLM tokens used)
- **Knowledge Base storage** (GB of documents)
- **Active conversations / month**

Define pricing tiers:
| Tier | Price | Conversations | KB Storage |
|---|---|---|---|
| Starter | ₹2,999/mo | 1,000 | 500 MB |
| Growth | ₹7,999/mo | 5,000 | 2 GB |
| Enterprise | Custom | Unlimited | Unlimited |

The Superadmin dashboard shows usage bars per college — and can **hard-limit** or **send warnings** when approaching limits.

#### 9. Platform Health Monitor
A real ops dashboard for you (the super admin):
- Total API calls across all tenants today.
- Which colleges are active vs. churned.
- Error rate by tenant.
- LLM latency p50/p95.

#### 10. Onboarding Flow for New Colleges
When a new tenant is created, instead of just a blank dashboard:
- A **step-by-step wizard** guides them: (1) Upload docs → (2) Configure bot → (3) Test it → (4) Copy embed code.
- This reduces time-to-value from days to **20 minutes**.

---

## 🗺️ Phased Execution Roadmap

```
Phase 4 (Current Sprint): RAG + Knowledge Base
  ├── Document upload API (FastAPI + S3/local storage)
  ├── Parsing pipeline (PyMuPDF / pdfplumber)
  ├── pgvector embedding store
  └── Query endpoint → retrieval → LLM response

Phase 5: Widget Embed
  ├── widget.js build (Preact + Vite library mode)
  ├── Shadow DOM isolation
  ├── Public /widget/:tenant/config API
  └── Floating chat bubble UI

Phase 6: Analytics
  ├── Conversation logging (store all messages in DB)
  ├── Analytics aggregation queries
  └── Analytics tab in Tenant Dashboard

Phase 7: Human Escalation
  ├── Ticket model in DB
  ├── Staff notification system (email/websocket)
  └── Staff reply dashboard

Phase 8: Monetization
  ├── Usage metering middleware
  ├── Subscription tier enforcement
  └── Superadmin billing dashboard
```

---

## Open Questions for You

> [!IMPORTANT]
> Before we start Phase 4, I need your decisions on a few things:

1. **LLM Provider**: OpenAI (GPT-4o) or Google (Gemini)? Or do you want to run a local model (Ollama) for cost savings?
2. **File Storage**: For document uploads, should we use local disk storage (simple, for now) or cloud storage like AWS S3 or Cloudflare R2?
3. **Widget Delivery**: Do you want to build the embeddable widget now in Phase 4, or first complete the full RAG backend and test via the management dashboard?
4. **Subscription/Billing**: Is monetization needed now or is this a future concern?
