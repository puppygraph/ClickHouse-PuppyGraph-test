# Clickhouse & PuppyGraph Setup and Configuration

## Clickhouse
- Start Clickhouse server:

```bash
docker run --name clickhouse-server  -d -e CLICKHOUSE_USER=username -e CLICKHOUSE_DEFAULT_ACCESS_MANAGEMENT=1 -e CLICKHOUSE_PASSWORD=password -p 8123:8123 -p 9000:9000/tcp clickhouse/clickhouse-server
```

- Enter the clickhouse client.

```bash
clickhouse-client --host localhost --port 9000 --user username --password password
```

- Create table with `create_table.sql`

- Insert data.

```sql
INSERT INTO ontime_202x SELECT * FROM s3('https://clickhouse-public-datasets.s3.amazonaws.com/ontime/csv_by_year/202*.csv.gz', CSVWithNames) SETTINGS max_insert_threads = 40;
```

## PuppyGraph

### No Cache
- Start PuppyGraph with no cache setting.

```bash
docker run -p 8081:8081 -p 8182:8182 -p 7687:7687 -e PUPPYGRAPH_PASSWORD=puppygraph123 -e DATAACCESS_DATA_CACHE_STRATEGY=never -d --name puppy --pull=always puppygraph/puppygraph:0.81
```

### Full Cache
- Start PuppyGraph with full cache enabled.
  
```bash
docker run -p 8081:8081 -p 8182:8182 -p 7687:7687 -e DATAACCESS_DATA_CACHE_LOADONSCHEMAUPDATE=false -e DATAACCESS_DATA_CACHE_FALLBACKTODIRECTLOAD=false -e DATAACCESS_FRONTEND_MAXLOCALCACHETASKCONCURRENCY=8 -d --name puppy puppygraph/puppygraph:0.81
```

**After** uploading schema, refresh the local cache for better loading performance.

```bash
curl  --user puppygraph:puppygraph123  http://localhost:8081/status 
curl --user puppygraph:puppygraph123 -X POST http://localhost:8081/ui-api/refreshLocalCache -d '{"viewIds": ["airport", "flight"]}'
```


