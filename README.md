# 🛡️ AI-Powered Transaction Compliance Checker

An end-to-end lightweight application where an **AI compliance agent** connects via the **Model Context Protocol (MCP)** to a mock financial transaction database and applies basic compliance rules — flagging suspicious transactions in real time.

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green?logo=fastapi)
![MCP](https://img.shields.io/badge/MCP-1.0+-purple)

---

## 📐 Architecture

```
┌──────────────────────┐
│   Web Dashboard      │  ← Premium HTML/CSS/JS UI
│   (Frontend)         │
└──────────┬───────────┘
           │  HTTP GET /api/report
┌──────────▼───────────┐
│   FastAPI Backend     │  ← Orchestration layer
│   (backend/main.py)  │
└──────────┬───────────┘
           │  Python call
┌──────────▼───────────┐
│   Compliance Agent    │  ← MCP Client
│   (agent/)           │
└──────────┬───────────┘
           │  MCP stdio
┌──────────▼───────────┐
│   MCP Server          │  ← Wraps data source
│   (server/)          │
└──────────┬───────────┘
           │  JSON read
┌──────────▼───────────┐
│   Mock Transaction DB │  ← 20 transactions
│   (data/)            │
└──────────────────────┘
```

## 🚦 Compliance Rules

| Rule | Trigger | Flag |
|------|---------|------|
| High Value | Amount > $10,000 | `HIGH_VALUE` |
| Sanctioned Country | Country in sanctions list | `SANCTIONED_COUNTRY` |

**Sanctioned countries:** Iran, North Korea, Cuba, Syria, Russia, Belarus, Myanmar, Venezuela

## 📁 Project Structure

```
├── data/
│   └── transactions.json    # Mock dataset (20 transactions)
├── server/
│   └── mcp_server.py        # MCP Server — exposes transactions
├── agent/
│   └── compliance_agent.py  # MCP Client — applies rules
├── backend/
│   └── main.py              # FastAPI backend
├── frontend/
│   └── index.html           # Web dashboard
├── requirements.txt
└── README.md
```

## 🚀 Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
cd backend
python main.py
```

### 3. Open the dashboard

Navigate to **http://localhost:8000** and click **▶ Run Agent**.

## 🖥️ Dashboard Features

- **Stats Cards** — Total, flagged, high-value, sanctioned, and clear counts
- **Flagged Transactions Table** — Sortable table with flag pills
- **Audit Log** — Timestamped entry for every transaction decision
- **Tabbed UI** — Switch between flagged view and audit log

## 🔧 How It Works

1. User clicks "Run Agent" on the dashboard
2. FastAPI backend invokes the **Compliance Agent**
3. Agent spawns the **MCP Server** as a subprocess (stdio transport)
4. Agent calls `get_transactions` tool via MCP protocol
5. Agent applies compliance rules to each transaction
6. Results (flagged list + audit log) returned to frontend

## 📜 License

MIT
