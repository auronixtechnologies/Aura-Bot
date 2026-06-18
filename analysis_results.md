# College AI Chatbot SaaS — MVP Readiness Analysis

This document provides a detailed breakdown of the current features implemented in the codebase, identifies architectural gaps, and presents a list of feature requirements to make the SaaS platform launch-ready as an MVP.

---

## 📊 1. Analysis of Completed Features

The application currently has a solid foundation for a multi-tenant B2B SaaS platform. Below is the list of functional capabilities already built:

### A. Tenant Isolation & Subdomain Routing
*   **Database Schema**: Designed with robust foreign keys to a central `tenants` table. Covers `users`, `chat_sessions`, `chat_messages`, `leads`, `tickets`, and `knowledge_chunks`.
*   **Header-Based Resolution**: Backend routes verify tenant context by checking the custom `X-Tenant` header.
*   **Frontend Resolver**: The React app reads the window hostname (e.g. `swehg.localhost`) and dynamically resolves the subdomain, appending the appropriate `X-Tenant` header to all Axios API requests.

### B. Knowledge Ingestion Pipeline & Hybrid Retrieval (RAG)
*   **Document Ingestion**: Backend API endpoints parse PDF, DOCX, and TXT files, segment them into semantic text chunks, generate embeddings, and insert them into a PostgreSQL database utilizing the `pgvector` extension.
*   **Hybrid Query Execution**: Retreivals execute both a vector similarity search (cosine distance) and a database Full-Text Search (keyword query) to merge the best-ranking context chunks.
*   **Observability Logging**: Tracks token retrieval details, search scores, latency (embedding, database, LLM), and logs thumbs up/down user feedback or failed questions.

### C. Automated Conversational State Machines
*   **Lead Capture Flow**: If the chatbot detects user interest in admission-related topics (e.g., fees, courses, application criteria), it triggers a state machine to politely collect student details (Name, Email, Phone, Course) step-by-step and registers them as a prospective lead.
*   **Staff Escalation Flow**: When a user queries for direct support or says "talk to human", the bot initiates a ticketing flow, creates a support ticket, and saves the full chat transcript.

### D. CRM & Observability Dashboards
*   **Admin CRM Screens**: Complete UI views to track incoming student leads, modify status codes, adjust lead priority scores, manage support tickets, and assign tickets to team members.
*   **Analytics Visualization**: Dashboards for tracking conversion rates, intent classifications, common questions, latency, and knowledge gaps (unanswered queries).

---

## 🧩 2. Gaps & Proposed Additional MVP Features

To launch this product commercially, several key infrastructure layers and components need to be fully realized:

### Feature 1: Configuration Persistence (Tenant Branding Settings)
> [!IMPORTANT]
> **Current Gap**: The `Tenant` database model only contains baseline columns (`id`, `name`, `subdomain`). Customized settings like brand styling colors, custom bot names, welcome messages, confidence levels, or webhook integrations are reset or simulated on the frontend.
*   **Proposed Solution**:
    *   Extend the `Tenant` DB model to store settings such as `bot_name`, `welcome_message`, `primary_color`, `confidence_threshold`, `webhook_url`, and custom domain configuration.
    *   Build standard `GET` and `PUT` backend endpoints to fetch and save these settings for the logged-in tenant.
    *   Update the front-end chat widget, sidebar, and playground to query this settings profile and display branded styling dynamically.

### Feature 2: Floating Embed Widget Bundle (`widget.js`)
> [!IMPORTANT]
> **Current Gap**: The settings panel displays a copyable script code block pointing to `https://cdn.collegeai.com/widget.js`, but this file does not exist in the codebase.
*   **Proposed Solution**:
    *   Create a lightweight, self-contained JavaScript bundle (`widget.js`) built with Vite in library mode.
    *   The script should programmatically build a toggleable floating chat bubble at the bottom right corner of the host web page.
    *   Utilize a **Shadow DOM** structure to encapsulate the widget's styles, ensuring university websites do not experience style overrides or layout conflicts.

### Feature 3: Real Notification Gateways (Email, SMS, Webhooks)
> [!IMPORTANT]
> **Current Gap**: Notifications are handled by a `MockNotificationService` which only outputs print statements to the developer console. Slack webhook alerts are also mocked.
*   **Proposed Solution**:
    *   Implement real service clients for email notifications (e.g. Resend, SendGrid, or SMTP) to send transactional updates to administrators and confirmation emails to students.
    *   Connect the Slack integration toggle in the backend. When a new ticket or hot lead is registered, execute a real POST request to the college's configured Slack Webhook URL.

### Feature 4: Active CNAME DNS Verification
*   **Proposed Solution**:
    *   Build a backend route `/api/tenants/verify-dns` that performs active lookup checks (using `dnspython` or a standard resolver) to ensure that the college's configured custom domain (e.g., `chat.college.edu`) correctly resolves to `cname.collegeai.com` before activating custom routing.
