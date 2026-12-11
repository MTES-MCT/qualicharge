# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

#### Orchestration

- Implement a flow launcher (launch)

#### Indicators

- Implement infrastructure indicators (t1, i1, i4, i7)
- Implement extract indicators (e4)
- Implement historicization (up)
- Implement usage indicators (u5, u6, u9, u10, u11, u12, u13)
- Add usage indicator u14
- Add extract indicator e5
- Add extract indicator e1
- Add extract indicators e2, e3 and e6

#### Quality

- Integrate Great-Expectations
- Add static expectations
  - Stations (AFIE, AFIP, P50E, PDCL, POWU, POWL, CRDF)
  - Locations (INSE, ADDR, LOCP)
  - Power supply (PDLM, NE10)
  - Operator and owner (OPEM, AMEM, SIRI)
- Add session expectations
  - Sesssions (DUPS, OVRS, LONS, NEGS, FRES)
  - Energy (ENEU, ENEA, ENEX, ODUR)
  - consistency (RATS, OCCT, SEST)
- Add status expectations
  - statuses (ERRT, FTRT, DUPT, FRET, OVRT)
  - pdc activity (INAC, DECL)
- Separate sessions and statuses expectations
- Implement expectations as indicators
- Implement historicization (up)
- Calculate the indicators per operational unit rather than per 'amenageur'

#### Cooling

- Extract old statuses

### Changed

- Upgrade API database to PG 15 / TimescaleDB 2.19
- Adjust level of historicization
- Update indicators table indexes
- Optimize queries for indexes added on session and status tables
- Add delay parameter for dynamic Expectations
- Extend quality to data without sessions
- Adjust controls :
  - OCCT : include long sessions
  - SEST : add energy threshold
  - ENEA : add power threshold
  - LONS : extend threshold to 7 days
  - ERRT : add 'inconnu' statuses
- Add OperationalUnit level for infrastructure and usage indicators
- Add a 15-day offset for session indicators (u5, u6, u9, u10, u11, u14, e4)
- Replace `statique` by `_pointdecharge` + `_station` for usage indicators u5, u6, u9, u10, u11, u14
- Filter statuses and sessions for e2 and e3 (without schedule)
- Add fields in e2 indicator :
  - statuses quality fields (`pseudo_occupe` and `pseudo_libre`)
  - sessions activity fields (`occupe_max`, `sessions_nb`, `energy_cum`)
- Add fields in e3 indicator :
  - "pleine occupation" fields (`pu_cum`, `pu_max`, `pu_len`)
  - sessions activity fields (`sature_max`, `sessions_nb`, `energy_cum`)
- Add "additional pools" in e1 indicator
- update the motorway network

#### Dependencies

- Upgrade `geopandas` to `1.2.0`
- Upgrade `great-expectations` to `1.24.1`
- Upgrade `pandas` to `3.1.0`
- Upgrade `prefect` to `3.9.0`
- Upgrade `psycopg` to `3.3.6`
- Upgrade `pyarrow` to `26.0.0`
- Upgrade `pydantic` to `2.14.2`
- Upgrade `s3fs` to `2026.9.0`

### Fixed

- Define a correct time range for queries using `lateststatus`
- (e2_e3_e6) Extend "pleine utilisation" latency to 10 min
- (e2_e3_e6) Add the no-status case

[unreleased]: https://github.com/MTES-MCT/qualicharge/
