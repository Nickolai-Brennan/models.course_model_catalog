# Database architecture v0.1.0
Apply migrations/001_initial.sql once to a fresh PostgreSQL database with PostGIS available. This is a draft migration, not a deployed database.

## Data dictionary
| Table | Grain / purpose |
|---|---|
| reference.course, hole, player, event | Canonical source identities; hole key course + number |
| acquisition.response | Immutable source response and retrieval time |
| course_geometry.architecture | Course design version and projected CRS |
| course_geometry.feature | Hole geometry feature in WGS84; transform before metric calculations |
| course_geometry.elevation_sample | Elevation point in meters |
| reference.event_setup | Event/course/round/revision |
| tracking.shot | Setup/player/hole/stroke |
| tracking.performance | Setup/player/as-of performance snapshot |
| course_environment.observation | Timestamped conditions or turf/climate record |
| registry.model, formula, metric, source_input, dependency | Catalog definitions and bindings |
| baselines.definition, snapshot | Baseline policy and frozen fitted parameters |
| validation.run, check_result | Execution and quality evidence |
| course_measurements.input_value | Materialized input by architecture/context/time |
| course_models.result | Metric by run/architecture/context |
| course_similarity.pair | Canonical unordered architecture pair |

## ERD
```mermaid
erDiagram
 COURSE ||--o{ HOLE : contains
 COURSE ||--o{ ARCHITECTURE : versions
 ARCHITECTURE ||--o{ FEATURE : contains
 FEATURE ||--o{ ELEVATION_SAMPLE : samples
 ARCHITECTURE ||--o{ EVENT_SETUP : hosts
 EVENT ||--o{ EVENT_SETUP : configures
 EVENT_SETUP ||--o{ SHOT : records
 PLAYER ||--o{ SHOT : plays
 MODEL ||--o{ FORMULA : owns
 FORMULA ||--|| METRIC : produces
 FORMULA ||--o{ BASELINE_DEFINITION : calibrates
 BASELINE_DEFINITION ||--o{ SNAPSHOT : versions
 RUN ||--o{ RESULT : generates
 METRIC ||--o{ RESULT : identifies
 ARCHITECTURE ||--o{ RESULT : describes
```

## Run
```sh
python -m unittest discover -s tests
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f migrations/001_initial.sql
python -m pip install "psycopg[binary]>=3,<4"
python scripts/load_registry.py
psql "$DATABASE_URL" -v ON_ERROR_STOP=1 -f tests/database_smoke.sql
```
## Limitations
Bindings are proposed storage contracts, not verified upstream field mappings. Derived inputs need materializers; geometry selectors need adapters. JSON result and context keys need domain-specific grain and type constraints before production. No calibrated baselines or live data. Migration is initial-only; do not rerun on an existing schema. Registry seed is initial-only. Validate against a disposable PostGIS instance before deployment.
