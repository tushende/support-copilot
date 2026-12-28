# Timing table (2026-12-28 10:29)

10 prompts, SIMULATED (no API calls)

| Way | Seconds | Speed-up vs sequential | Failed calls |
|---|---|---|---|
| sequential | 16.2 | 1.0x | 0 |
| concurrent, limit 10 | 2.3 | 7.1x | 0 |
| concurrent, limit 2 | 8.9 | 1.8x | 0 |

## Why is limit 2 slower but safer? (write 1 sentence)

