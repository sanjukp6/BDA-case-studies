# Installation & Setup Guide — Module 3 (MongoDB & ACID Transactions)

Tested on **Ubuntu 26.04 (WSL2)** with **MongoDB** and **Python (`pymongo`)**.

## 1. Install MongoDB & `mongosh`
Follow the official MongoDB Community Edition installation steps for Ubuntu:
```bash
sudo apt update
sudo apt install -y mongodb-org mongodb-mongosh python3-pymongo
mongod --version
mongosh --version
```

## 2. Configure Replica Set (`rs0`) for Multi-Document ACID Transactions
Multi-document ACID transactions (`session.with_transaction()` / `session.startTransaction()`) require a replica set deployment:
```bash
sudo pkill -f mongod || true
mkdir -p ~/mongodb_rs0
sudo chown -R "$USER:$USER" ~/mongodb_rs0

mongod --replSet rs0 --bind_ip 127.0.0.1 --port 27017 --dbpath ~/mongodb_rs0 --fork --logpath ~/mongodb_rs0/mongod.log

mongosh --quiet --eval '
try {
  rs.initiate({ _id: "rs0", members: [{ _id: 0, host: "127.0.0.1:27017" }] });
} catch (e) {}
for (let i = 0; i < 30; i++) {
  try {
    if (db.adminCommand({ hello: 1 }).isWritablePrimary) break;
  } catch (e) {}
  sleep(500);
}
'
```
