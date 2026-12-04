import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from pymongo import MongoClient
from pymongo.read_concern import ReadConcern
from pymongo.read_preferences import Primary
from pymongo.write_concern import WriteConcern

URI = "mongodb://127.0.0.1:27017/?replicaSet=rs0"
SEED_FILE = Path("Module3/Project3_ACID_Asset_Ledger/input/portfolios_seed.json")


def run_ledger():
    client = MongoClient(URI)
    db = client["asset_ledger_db"]

    db.portfolios.drop()
    db.ledger_logs.drop()
    db.create_collection("portfolios")
    db.create_collection("ledger_logs")

    portfolios_data = json.loads(SEED_FILE.read_text(encoding="utf-8"))

    print("=== 1. Seeding Polymorphic Portfolios Collection ===")
    seed_res = db.portfolios.insert_many(portfolios_data)
    print(f"Inserted {len(seed_res.inserted_ids)} portfolios.")

    print("\n=== 2. Executing Atomic Multi-Document Settlement (PF-1001 -> PF-1002: 100 AAPL @ $190.00 = $19,000) ===")
    transfer_units = 100
    settlement_price = 190.00
    settlement_amount = transfer_units * settlement_price
    ts_iso = datetime.now(timezone.utc).isoformat()
    tx_id = f"TXN-{int(datetime.now(timezone.utc).timestamp() * 1000)}"
    tx_hash = hashlib.sha256(
        f"{tx_id}|PF-1001|PF-1002|AAPL|{transfer_units}|{settlement_amount}".encode("utf-8")
    ).hexdigest()

    def settlement_txn(session):
        tx_db = session.client["asset_ledger_db"]
        portfolios_col = tx_db["portfolios"]
        logs_col = tx_db["ledger_logs"]

        sender_res = portfolios_col.update_one(
            {
                "portfolio_id": "PF-1001",
                "compliance_tier": "TIER_1_VERIFIED",
                "holdings": {"$elemMatch": {"symbol": "AAPL", "units": {"$gte": transfer_units}}},
            },
            {
                "$inc": {
                    "holdings.$.units": -transfer_units,
                    "cash_balance": settlement_amount,
                }
            },
            session=session,
        )
        if sender_res.modified_count != 1:
            raise RuntimeError("Sender portfolio validation or balance check failed")

        receiver_has_aapl = portfolios_col.count_documents(
            {"portfolio_id": "PF-1002", "holdings.symbol": "AAPL"},
            session=session,
        )

        if receiver_has_aapl > 0:
            receiver_res = portfolios_col.update_one(
                {"portfolio_id": "PF-1002", "holdings.symbol": "AAPL"},
                {
                    "$inc": {
                        "holdings.$.units": transfer_units,
                        "cash_balance": -settlement_amount,
                    }
                },
                session=session,
            )
        else:
            receiver_res = portfolios_col.update_one(
                {"portfolio_id": "PF-1002", "cash_balance": {"$gte": settlement_amount}},
                {
                    "$inc": {"cash_balance": -settlement_amount},
                    "$push": {
                        "holdings": {
                            "asset_type": "EQUITY",
                            "symbol": "AAPL",
                            "units": transfer_units,
                            "avg_cost": settlement_price,
                            "metadata": {
                                "exchange": "NASDAQ",
                                "sector": "Technology",
                                "isin": "US0378331005",
                            },
                        }
                    },
                },
                session=session,
            )

        if receiver_res.modified_count != 1:
            raise RuntimeError("Receiver settlement update failed")

        logs_col.insert_one(
            {
                "tx_id": tx_id,
                "tx_hash_sha256": tx_hash,
                "from_portfolio": "PF-1001",
                "to_portfolio": "PF-1002",
                "symbol": "AAPL",
                "units_transferred": transfer_units,
                "settlement_amount_usd": settlement_amount,
                "compliance_tag": "FINRA_SEC_T1_CLEARED",
                "status": "COMMITTED",
                "recorded_at": ts_iso,
            },
            session=session,
        )

    with client.start_session() as session:
        session.with_transaction(
            settlement_txn,
            read_concern=ReadConcern("snapshot"),
            write_concern=WriteConcern("majority", wtimeout=5000),
            read_preference=Primary(),
        )

    print(f"Transaction COMMITTED successfully: {tx_id}")

    print("\n=== 3. Updated Portfolios State ===")
    updated_portfolios = list(db.portfolios.find({}, {"_id": 0}))
    print(json.dumps(updated_portfolios, indent=2))

    print("\n=== 4. Append-Only Audit Trail (ledger_logs) ===")
    audit_logs = list(db.ledger_logs.find({}, {"_id": 0}))
    print(json.dumps(audit_logs, indent=2))

    client.close()


if __name__ == "__main__":
    run_ledger()
