# Privacy Compliance Autopilot

**Automate your data privacy—monitor agreements, detect breaches, and file deletion requests automatically.**

## What is this?

Privacy Compliance Autopilot is a SaaS dashboard that takes the friction out of managing your digital footprint. It monitors data-sharing agreements across Google, Meta, Amazon, and credit bureaus; automatically generates GDPR/CCPA deletion requests when companies change terms or get breached; and delivers quarterly privacy health reports. No more manual tracking, no more missed opt-out deadlines.

## Features

- **Multi-Service Monitoring** – Track data-sharing agreements with Google, Meta, Amazon, and major credit bureaus from a unified dashboard
- **Real-Time ToS Change Detection** – Automatic alerts when terms of service change, with parsed diffs and impact analysis
- **Breach Monitoring** – Integration with Have I Been Pwned API to instantly flag compromised accounts
- **Auto-Generated Deletion Requests** – One-click GDPR Article 17 and CCPA deletion letter generation, with email delivery and tracking
- **Privacy Score Reports** – Quarterly health reports with actionable recommendations and exposure metrics
- **OAuth Connectors** – Secure, read-only access to account data exports for tracking and analysis
- **Opt-Out Status Tracking** – Real-time visibility into which services you've requested deletion from
- **Scheduled Monitoring** – Background jobs that continuously scan for breaches and ToS changes

## Quick Start

### Installation

1. **Clone and install dependencies:**
   ```bash
   git clone <repo-url>
   cd privacy-compliance-autopilot
   pip install -e .
   ```

2. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your API keys (HIBP, OAuth credentials, etc.)
   ```

3. **Initialize the database:**
   ```bash
   python -m app.database
   ```

4. **Start the server:**
   ```bash
   uvicorn app.main:app --reload
   ```

The dashboard will be available at `http://localhost:8000`.

## Usage

### Monitor a Service

```python
# POST /api/services
{
  "name": "Google",
  "provider": "google",
  "email": "user@gmail.com"
}
```

### Check Privacy Score

```python
# GET /api/privacy-score
# Returns aggregate exposure score, breach count, pending deletions
{
  "overall_score": 72,
  "services_monitored": 4,
  "active_breaches": 2,
  "pending_deletions": 1
}
```

### Auto-Generate Deletion Request

```python
# POST /api/deletion-requests
{
  "service_id": "google-123",
  "type": "gdpr"  # or "ccpa"
}
# Auto-generates letter, sends via email, tracks delivery
```

### View ToS Changes

```python
# GET /api/tos-changes
# Lists recent terms-of-service changes with parsed diffs and severity
```

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy, PostgreSQL
- **Authentication:** OAuth 2.0 (Google, Meta, Amazon)
- **Integrations:** Have I Been Pwned API, email webhooks
- **Scheduling:** APScheduler (background breach/ToS monitoring)
- **Infrastructure:** Docker, environment-based config

## License

MIT