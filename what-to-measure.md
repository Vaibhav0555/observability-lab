# What to measure in my lab

## notes-api (service → RED)
| Letter | What I measure | Bad sign |
|---|---|---|
| Rate | requests per second | sudden drop to 0 (API down or no traffic) |
| Errors | % of requests returning 5xx | above 5% for 5 minutes |
| Duration | p95 / p99 response time (not average) | p95 above 1 second |

## postgres (service → RED)
| Letter | What I measure | Bad sign |
|---|---|---|
| Rate | queries per second | sudden drop or huge spike |
| Errors | failed queries, "too many connections" errors | any connection errors |
| Duration | p95 query time | slow queries above 500 ms |

## server / node (resource → USE)
| Resource | Utilization | Saturation | Errors |
|---|---|---|---|
| CPU | % CPU busy | tasks waiting for CPU (load average) | - |
| Memory | % memory used | swapping, OOMKilled processes | OOM kill events |
| Disk | % disk space used | requests waiting to read/write | disk read/write errors |
| Network | bandwidth used | packets waiting / queued | dropped or error packets |

## The first alert I would set
"More than 5% of notes-api requests return 5xx for 5 minutes."
Why: it watches what users actually feel. If it fires, users are hurting,
whatever the cause. Memory and disk alerts come next as early warnings.
