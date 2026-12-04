# Installation & Setup Guide — Module 4 (Apache Pig & Apache Hive on Hadoop)

Tested on **Ubuntu (WSL2)** with **Hadoop 3.4.3**, **Apache Pig 0.17.0**, and **Apache Hive 4.0.0** (embedded Derby metastore on HDFS + MapReduce JobHistory server).

## 1. Install Apache Pig (0.17.0) & Apache Hive (4.0.0)
```bash
cd ~

wget -q [https://dlcdn.apache.org/pig/pig-0.17.0/pig-0.17.0.tar.gz](https://dlcdn.apache.org/pig/pig-0.17.0/pig-0.17.0.tar.gz) || \
  wget -q [https://archive.apache.org/dist/pig/pig-0.17.0/pig-0.17.0.tar.gz](https://archive.apache.org/dist/pig/pig-0.17.0/pig-0.17.0.tar.gz)
tar -xzf pig-0.17.0.tar.gz
mv pig-0.17.0 "$HOME/pig"
rm -f pig-0.17.0.tar.gz

wget -q [https://dlcdn.apache.org/hive/hive-4.0.0/apache-hive-4.0.0-bin.tar.gz](https://dlcdn.apache.org/hive/hive-4.0.0/apache-hive-4.0.0-bin.tar.gz) || \
  wget -q [https://archive.apache.org/dist/hive/hive-4.0.0/apache-hive-4.0.0-bin.tar.gz](https://archive.apache.org/dist/hive/hive-4.0.0/apache-hive-4.0.0-bin.tar.gz)
tar -xzf apache-hive-4.0.0-bin.tar.gz
mv apache-hive-4.0.0-bin "$HOME/hive"
rm -f apache-hive-4.0.0-bin.tar.gz
cat << 'EOF' >> ~/.bashrc

export PIG_HOME=$HOME/pig
export HIVE_HOME=$HOME/hive
export HADOOP_CONF_DIR=$HADOOP_HOME/etc/hadoop
export PATH=$PATH:$PIG_HOME/bin:$HIVE_HOME/bin
