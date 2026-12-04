const db = db.getSiblingDB("iot_telemetry_db");
db.sensor_buckets.drop();
db.createCollection("sensor_buckets");

const fs = require("fs");
const path = require("path");
const streamData = JSON.parse(
  fs.readFileSync(path.join(process.cwd(), "Module3/Project2_IoT_Telemetry/input/telemetry_stream.json"), "utf8")
);

print("=== 1. Bucket Pattern Ingestion ($push, $inc, $min, $max with upsert) ===");
for (const reading of streamData) {
  db.sensor_buckets.updateOne(
    { device_id: reading.device_id, start_time: new Date(reading.bucket_start) },
    {
      $setOnInsert: {
        device_id: reading.device_id,
        factory: reading.factory,
        start_time: new Date(reading.bucket_start)
      },
      $push: {
        metrics: {
          ts: new Date(reading.ts),
          temp_c: reading.temp_c,
          vibration_mm_s: reading.vibration_mm_s,
          voltage_v: reading.voltage_v
        }
      },
      $inc: { reading_count: 1 },
      $min: { min_temp_c: reading.temp_c, min_voltage_v: reading.voltage_v },
      $max: { max_temp_c: reading.temp_c, max_vibration_mm_s: reading.vibration_mm_s }
    },
    { upsert: true }
  );
}
printjson(db.sensor_buckets.find({}, { _id: 0, device_id: 1, factory: 1, reading_count: 1, min_temp_c: 1, max_temp_c: 1, max_vibration_mm_s: 1 }).toArray());

print("\n=== 2. Deploying Compound Index { device_id: 1, start_time: 1 } ===");
db.sensor_buckets.createIndex({ device_id: 1, start_time: 1 }, { name: "idx_device_start_time" });
printjson(db.sensor_buckets.getIndexes().map(idx => ({ name: idx.name, key: idx.key })));

print("\n=== 3. Real-Time Telemetry Analytics & Threshold Alerts by Factory ===");
const analytics = db.sensor_buckets.aggregate([
  {
    $match: {
      start_time: {
        $gte: new Date("2026-12-04T09:00:00Z"),
        $lte: new Date("2026-12-04T12:00:00Z")
      }
    }
  },
  { $unwind: "$metrics" },
  {
    $group: {
      _id: { factory: "$factory", device_id: "$device_id" },
      samples: { $sum: 1 },
      avg_temp_c: { $avg: "$metrics.temp_c" },
      max_temp_spike_c: { $max: "$metrics.temp_c" },
      max_vibration_mm_s: { $max: "$metrics.vibration_mm_s" },
      min_voltage_v: { $min: "$metrics.voltage_v" }
    }
  },
  {
    $project: {
      _id: 0,
      factory: "$_id.factory",
      device_id: "$_id.device_id",
      samples: 1,
      avg_temp_c: { $round: ["$avg_temp_c", 2] },
      max_temp_spike_c: { $round: ["$max_temp_spike_c", 2] },
      max_vibration_mm_s: { $round: ["$max_vibration_mm_s", 2] },
      min_voltage_v: { $round: ["$min_voltage_v", 2] },
      alert_status: {
        $cond: {
          if: { $or: [{ $gte: ["$max_temp_spike_c", 80] }, { $gte: ["$max_vibration_mm_s", 5.0] }] },
          then: "ALERT_HIGH_THERMAL_OR_VIBRATION",
          else: "NORMAL"
        }
      }
    }
  },
  { $sort: { factory: 1, device_id: 1 } }
]).toArray();
printjson(analytics);
