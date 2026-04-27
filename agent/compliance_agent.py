"""
Compliance Agent — MCP Client
Connects to the MCP server via stdio, fetches transactions,
applies compliance rules, and returns flagged results + audit log.
"""

import asyncio
import json
import sys
import os
from datetime import datetime
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# ──────────────────────────────────────────────
# Compliance Rules Configuration
# ──────────────────────────────────────────────
AMOUNT_THRESHOLD = 10_000          # Flag transactions above this value (USD)

SANCTIONED_COUNTRIES = {
    "Iran", "North Korea", "Cuba", "Syria",
    "Russia", "Belarus", "Myanmar", "Venezuela",
}

# Path to the MCP server script
SERVER_SCRIPT = os.path.join(
    os.path.dirname(os.path.dirname(__file__)), "server", "mcp_server.py"
)


def apply_compliance_rules(transactions: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Evaluate each transaction against compliance rules.

    Returns:
        flagged_transactions: list of dicts with added 'flags' key
        audit_log: list of audit entries per transaction
    """
    flagged = []
    audit_log = []

    for txn in transactions:
        flags = []
        reasons = []

        # Rule 1 — High-value threshold
        if txn["amount"] > AMOUNT_THRESHOLD:
            flags.append("HIGH_VALUE")
            reasons.append(f"Amount ${txn['amount']:,.2f} exceeds threshold ${AMOUNT_THRESHOLD:,}")

        # Rule 2 — Sanctioned country
        if txn["country"] in SANCTIONED_COUNTRIES:
            flags.append("SANCTIONED_COUNTRY")
            reasons.append(f"Country '{txn['country']}' is on the sanctions list")

        # Audit entry for every transaction
        status = "FLAGGED" if flags else "CLEAR"
        audit_entry = {
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "transaction_id": txn["id"],
            "sender": txn["sender"],
            "receiver": txn["receiver"],
            "amount": txn["amount"],
            "country": txn["country"],
            "status": status,
            "flags": flags,
            "reasons": reasons,
        }
        audit_log.append(audit_entry)

        if flags:
            flagged_txn = {**txn, "flags": flags, "reasons": reasons}
            flagged.append(flagged_txn)

    return flagged, audit_log


async def run_agent() -> dict:
    """
    Main agent coroutine.
    1. Spawns the MCP server as a subprocess.
    2. Fetches all transactions via the 'get_transactions' tool.
    3. Applies compliance rules.
    4. Returns a report dict with flagged transactions and audit log.
    """
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[SERVER_SCRIPT],
        env=None,
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # Call the MCP tool
            result = await session.call_tool("get_transactions", arguments={})
            raw_text = result.content[0].text
            transactions = json.loads(raw_text)

            flagged, audit_log = apply_compliance_rules(transactions)

            report = {
                "generated_at": datetime.utcnow().isoformat() + "Z",
                "total_transactions": len(transactions),
                "total_flagged": len(flagged),
                "flagged_transactions": flagged,
                "audit_log": audit_log,
            }

            return report


def get_compliance_report() -> dict:
    """Synchronous wrapper around the async agent for use in FastAPI."""
    return asyncio.run(run_agent())


if __name__ == "__main__":
    report = get_compliance_report()
    print(json.dumps(report, indent=2))
