# Installation & Setup Guide — Module 2 (Apache Hadoop 3.4.3)

Tested on **Ubuntu 26.04 (WSL2)**.

## 1. Install Java 11 & OpenSSH
```bash
sudo apt update
sudo apt install -y openjdk-11-jdk openssh-server openssh-client
java -version
```

## 2. Configure Passwordless SSH
```bash
sudo service ssh start
ssh-keygen -t rsa -P '' -f ~/.ssh/id_rsa
cat ~/.ssh/id_rsa.pub >> ~/.ssh/authorized_keys
chmod 600 ~/.ssh/authorized_keys
ssh -o StrictHostKeyChecking=no localhost "echo SSH_READY"
```

## 3. Download & Install Apache Hadoop 3.4.3
```bash
cd ~
wget https://dlcdn.apache.org/hadoop/common/hadoop-3.4.3/hadoop-3.4.3.tar.gz
tar -xzf hadoop-3.4.3.tar.gz
mv hadoop-3.4.3 ~/hadoop
rm hadoop-3.4.3.tar.gz
```

Add environment variables to `~/.bashrc`:
```bash
export JAVA_HOME=/usr/lib/jvm/java-11-openjdk-amd64
export HADOOP_HOME=$HOME/hadoop
export HADOOP_INSTALL=$HADOOP_HOME
export HADOOP_MAPRED_HOME=$HADOOP_HOME
export HADOOP_COMMON_HOME=$HADOOP_HOME
export HADOOP_HDFS_HOME=$HADOOP_HOME
export YARN_HOME=$HADOOP_HOME
export HADOOP_COMMON_LIB_NATIVE_DIR=$HADOOP_HOME/lib/native
export PATH=$PATH:$HADOOP_HOME/sbin:$HADOOP_HOME/bin
```
Reload `~/.bashrc` and verify:
```bash
source ~/.bashrc
hadoop version
```

## 4. Configure Pseudo-Distributed Mode
Set `JAVA_HOME` in `$HADOOP_HOME/etc/hadoop/hadoop-env.sh` and configure:
* `core-site.xml` — `fs.defaultFS = hdfs://localhost:9000`
* `hdfs-site.xml` — `dfs.replication = 1` (single-node WSL), `dfs.blocksize = 134217728` (128 MB), and NameNode/DataNode directories under `~/hadoopdata/hdfs/`
* `mapred-site.xml` — `mapreduce.framework.name = yarn` with container memory tuned for 8 GB RAM
* `yarn-site.xml` — `yarn.nodemanager.aux-services = mapreduce_shuffle`

## 5. Format NameNode & Start Services
```bash
hdfs namenode -format -force
start-dfs.sh
start-yarn.sh
jps
```
Verify all 5 daemons are running: `NameNode`, `DataNode`, `SecondaryNameNode`, `ResourceManager`, and `NodeManager`.
