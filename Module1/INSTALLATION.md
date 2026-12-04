# Installation & Setup Guide

Tested on **Ubuntu 26.04 (WSL2)**.

## 1. Prerequisites (Python 3)
Verify Python 3 is installed (used for Program 1):
```bash
python3 --version
```
If not installed:
```bash
sudo apt update && sudo apt install -y python3
```

## 2. Install & Start MySQL Server
```bash
sudo apt update
sudo apt install -y mysql-server
sudo service mysql start
```
Verify MySQL access:
```bash
sudo mysql -e "SELECT VERSION();"
```

## 3. Install & Start MongoDB (Ubuntu 26.04)
Import the MongoDB GPG key, add the repository, and install:
```bash
sudo apt install -y ca-certificates curl gnupg
curl -fsSL https://pgp.mongodb.com/server-9.asc | sudo gpg --dearmor -o /usr/share/keyrings/mongodb-server-9.0.gpg
echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-9.0.gpg ] https://repo.mongodb.com/apt/ubuntu resolute/mongodb-org/9.0 multiverse" | sudo tee /etc/apt/sources.list.d/mongodb-org-9.0.list
sudo apt update && sudo apt install -y mongodb-org
```

Start MongoDB:
```bash
sudo systemctl start mongod
```

*If systemd is disabled in WSL, start `mongod` manually:*
```bash
mkdir -p ~/mongodb_data
mongod --dbpath ~/mongodb_data --fork --logpath ~/mongodb_data/mongod.log
```

Verify MongoDB shell:
```bash
mongosh --version
```
