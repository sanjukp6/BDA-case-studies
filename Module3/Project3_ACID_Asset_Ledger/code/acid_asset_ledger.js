const conn = new Mongo("mongodb://127.0.0.1:27017/?replicaSet=rs0");
const ledgerDb = conn.getDB("asset_ledger_db");

ledgerDb.portfolios.drop();
ledgerDb.ledger_logs.drop();
ledgerDb.createCollection("portfolios");
ledgerDb.createCollection("ledger_logs");

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const portfoliosData = JSON.parse(
  fs.readFileSync(path.join(process.cwd(), "Module3/Project3_ACID_Asset_Ledger/input/portfolios_seed.json"), "utf8")
);

print("=== 1. Seeding Polymorphic Portfolios Collection ===");
printjson(ledgerDb.portfolios.insertMany(portfoliosData));

print("\n=== 2. Executing Atomic Multi-Document Settlement (PF-1001 -> PF-1002: 100 AAPL @ $190.00 = $19,000) ===");
const transferUnits = 100;
const settlementPrice = 190.00;
const settlementAmount = transferUnits * settlementPrice;
const txId = "TXN-" + Date.now();
const txHash = crypto
  .createHash("sha256")
  .update(`${txId}|PF-1001|PF-1002|AAPL|${transferUnits}|${settlementAmount}`)
  .digest("hex");

const session = conn.startSession({ causalConsistency: true });
let committed = false;

try {
  session.startTransaction({
    readConcern: { level: "snapshot" },
    writeConcern: { w: "majority" }
  });

  const txDb = session.getDatabase("asset_ledger_db");
  const portfoliosCol = txDb.getCollection("portfolios");
  const logsCol = txDb.getCollection("ledger_logs");

  const senderRes = portfoliosCol.updateOne(
    {
      portfolio_id: "PF-1001",
      compliance_tier: "TIER_1_VERIFIED",
      holdings: { $elemMatch: { symbol: "AAPL", units: { $gte: transferUnits } } }
    },
    {
      $inc: {
        "holdings.$.units": -transferUnits,
        cash_balance: settlementAmount
      }
    },
    { session }
  );

  if (senderRes.modifiedCount !== 1) {
    throw new Error("Sender portfolio validation or balance check failed");
  }

  const receiverExists = portfoliosCol.countDocuments(
    { portfolio_id: "PF-1002", "holdings.symbol": "AAPL" },
    { session }
  );

  let receiverRes;
  if (receiverExists > 0) {
    receiverRes = portfoliosCol.updateOne(
      { portfolio_id: "PF-1002", "holdings.symbol": "AAPL" },
      {
        $inc: {
          "holdings.$.units": transferUnits,
          cash_balance: -settlementAmount
        }
      },
      { session }
    );
  } else {
    receiverRes = portfoliosCol.updateOne(
      { portfolio_id: "PF-1002", cash_balance: { $gte: settlementAmount } },
      {
        $inc: { cash_balance: -settlementAmount },
        $push: {
          holdings: {
            asset_type: "EQUITY",
            symbol: "AAPL",
            units: transferUnits,
            avg_cost: settlementPrice,
            metadata: {
              exchange: "NASDAQ",
              sector: "Technology",
              isin: "US0378331005"
            }
          }
        }
      },
      { session }
    );
  }

  if (receiverRes.modifiedCount !== 1) {
    throw new Error("Receiver settlement update failed");
  }

  logsCol.insertOne(
    {
      tx_id: txId,
      tx_hash_sha256: txHash,
      from_portfolio: "PF-1001",
      to_portfolio: "PF-1002",
      symbol: "AAPL",
      units_transferred: transferUnits,
      settlement_amount_usd: settlementAmount,
      compliance_tag: "FINRA_SEC_T1_CLEARED",
      status: "COMMITTED",
      recorded_at: new Date().toISOString()
    },
    { session }
  );

  session.commitTransaction();
  committed = true;
  print("Transaction COMMITTED successfully: " + txId);
} catch (err) {
  print("Error during transaction: " + (err && err.stack ? err.stack : err));
  try {
    session.abortTransaction();
  } catch (abortErr) {
    print("Abort note: " + (abortErr && abortErr.message ? abortErr.message : abortErr));
  }
} finally {
  session.endSession();
}

if (committed) {
  print("\n=== 3. Updated Portfolios State ===");
  printjson(ledgerDb.portfolios.find({}, { _id: 0 }).toArray());

  print("\n=== 4. Append-Only Audit Trail (ledger_logs) ===");
  printjson(ledgerDb.ledger_logs.find({}, { _id: 0 }).toArray());
}
