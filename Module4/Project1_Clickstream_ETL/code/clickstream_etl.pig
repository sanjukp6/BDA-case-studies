raw_logs = LOAD '/module4/pig/clickstream_input/banking_clickstream.log'
           USING TextLoader()
           AS (line:chararray);

parsed_logs = FOREACH raw_logs GENERATE
  REGEX_EXTRACT(line, '^(\\S+)\\s+\\[([^\\]]+)\\]\\s+"(\\S+)\\s+(\\S+)\\s+[^"]+"\\s+(\\d{3})\\s+"([^"]*)"', 1) AS ip_address:chararray,
  REGEX_EXTRACT(line, '^(\\S+)\\s+\\[([^\\]]+)\\]\\s+"(\\S+)\\s+(\\S+)\\s+[^"]+"\\s+(\\d{3})\\s+"([^"]*)"', 2) AS timestamp:chararray,
  REGEX_EXTRACT(line, '^(\\S+)\\s+\\[([^\\]]+)\\]\\s+"(\\S+)\\s+(\\S+)\\s+[^"]+"\\s+(\\d{3})\\s+"([^"]*)"', 3) AS http_method:chararray,
  REGEX_EXTRACT(line, '^(\\S+)\\s+\\[([^\\]]+)\\]\\s+"(\\S+)\\s+(\\S+)\\s+[^"]+"\\s+(\\d{3})\\s+"([^"]*)"', 4) AS request_url:chararray,
  (int)REGEX_EXTRACT(line, '^(\\S+)\\s+\\[([^\\]]+)\\]\\s+"(\\S+)\\s+(\\S+)\\s+[^"]+"\\s+(\\d{3})\\s+"([^"]*)"', 5) AS status_code:int,
  REGEX_EXTRACT(line, '^(\\S+)\\s+\\[([^\\]]+)\\]\\s+"(\\S+)\\s+(\\S+)\\s+[^"]+"\\s+(\\d{3})\\s+"([^"]*)"', 6) AS user_agent:chararray;

valid_logs = FILTER parsed_logs BY
  ip_address IS NOT NULL AND ip_address != '' AND
  timestamp IS NOT NULL AND timestamp != '' AND
  http_method IS NOT NULL AND http_method != '' AND
  request_url IS NOT NULL AND STARTSWITH(request_url, '/api/') AND
  status_code IS NOT NULL AND status_code >= 200 AND status_code < 300 AND
  user_agent IS NOT NULL AND NOT (user_agent MATCHES '.*InternalBankBot.*');

sanitized_clickstream = FOREACH valid_logs GENERATE
  CONCAT('IP_HASH_', SUBSTRING(ip_address, 0, 7), '_MASKED') AS masked_ip:chararray,
  timestamp AS event_timestamp:chararray,
  http_method AS http_method:chararray,
  request_url AS endpoint:chararray,
  status_code AS status_code:int,
  user_agent AS user_agent:chararray;

STORE sanitized_clickstream
  INTO '/module4/pig/clickstream_output'
  USING PigStorage('|');

DUMP sanitized_clickstream;
