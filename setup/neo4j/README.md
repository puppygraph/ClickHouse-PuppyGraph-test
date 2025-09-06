# Neo4j Setup and Configuration
- Download data, decompress them and and remove the headers:
```bash
aws s3 sync s3://clickhouse-public-datasets/ontime/csv_by_year/ ./raw_data/ontime_202x/ \
  --no-sign-request \
  --exclude "*" \
  --include "*202*.csv"

gunzip ./raw_data/ontime_202x/*202*.csv.gz

sed -i '1d' ./raw_data/ontime_202x/*202*.csv
```

- Import data:

Move `flight_header.csv` and `airport.csv` to `raw_data/ontime_202x/` directory, then start the import process.
```bash
mv flight_header.csv airport.csv ./raw_data/ontime_202x/
```

```bash
docker run --rm \
  --name neo4j-import \
  -v ./data/neo4j_data:/data \
  -v ./raw_data/ontime_202x:/import_data \
  neo4j:latest \
  neo4j-admin database import full neo4j \
  --nodes="Airport=/import_data/airport.csv" \
  --relationships="Flight=/import_data/flight_header.csv,/import_data/202\d\.csv"
```

- Start Neo4j with APOC enabled.
  
```bash
docker run -d \
  --name neo4j-apoc \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  -e NEO4J_apoc_export_file_enabled=true \
  -e NEO4J_apoc_import_file_enabled=true \
  -e NEO4J_apoc_import_file_use__neo4j__config=true \
  -e NEO4JLABS_PLUGINS=\[\"apoc\"\] \
  -v ./data/neo4j_data:/data \
  -v ./plugins:/plugins \
  neo4j:2025.06.2-community
```

- Create indexes for performance optimization:
```cypher
CREATE INDEX flight_year_index FOR ()-[f:Flight]->() ON (f.Year);
CREATE INDEX flight_flightdate_index FOR ()-[f:Flight]->() ON (f.FlightDate);
```