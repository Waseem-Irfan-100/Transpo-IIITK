# Import report

Source: `../data/db_export/transpo_database.xlsx`

## Counts

| What | n |
|---|---|
| trips in source (distinct ids) | 264 |
| exact duplicates dropped | 0 |
| dropped by decision | 0 |
| quarantined trips | 0 |
| rows left out (no time) | 21 |
| trips imported | 264 |
| stop_times imported | 1517 |
| stops | 92 |
| same-bus identity collisions | 0 |

## Exact duplicates dropped (kept first)

none

## Dropped by your decisions

none

## Cut by your decisions

none

## Quarantined trips - NOT imported, need your decision (0)

| Trip | Issue | Detail |
|---|---|---|

## Rows left out - need input (21)

| Trip | Detail |
|---|---|
| trip_182 | Changaramkulam 00:05: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Edappal 00:20: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Kuttipuram 00:35: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Valanchery 00:45: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Kottakkal 01:05: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Kozhikode University 01:40: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Kozhikode 02:10: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Koyilandy 03:00: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Vadakara 03:40: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Thalassery 04:20: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Kuthuparamba 04:40: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Mattannur 05:00: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Iritty 05:20: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Payyavoor 05:55: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Chandanakampara 06:15: first of two joined buses (00:05-06:15, no observed stop) - split from trip_182, needs your decision |
| trip_182 | Erumely (no time): no time in the sheet and it follows Kunnamkulam (Thrissur district) - not a plausible stop |
| trip_382 | Kozhikode 01:55: destination written first; arrives after midnight (next day) - the time rules are strictly 24h ascending, needs your decision |
| trip_382 | Kannur 04:25: destination written first; arrives after midnight (next day) - the time rules are strictly 24h ascending, needs your decision |
| trip_391 | Kozhikode 00:05: destination written first; arrives after midnight (next day) - the time rules are strictly 24h ascending, needs your decision |
| trip_391 | Perikkalloor 01:05: destination written first; arrives after midnight (next day) - the time rules are strictly 24h ascending, needs your decision |
| trip_392 | Kozhikode 02:20: destination written first; arrives after midnight (next day) - the time rules are strictly 24h ascending, needs your decision |

## Warnings (imported anyway)


## Observed -> estimated demotions: 0 rows


## Same-bus identity collisions: 0 (see source_collisions.csv)


## Stops without lat/lon: []

