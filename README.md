# route-selection-lab

Created and owned by Shoukhin.

Offline longest-prefix route selection with administrative distance, metric, and equal-cost route reporting.

## Usage (Python 3.10+)

```sh
python tool.py scenario.json
python -m unittest -v
```

Example JSON input:

```json
{
  "routes": [
    {
      "id": "default",
      "prefix": "0.0.0.0/0",
      "distance": 100,
      "metric": 0
    },
    {
      "id": "local-a",
      "prefix": "192.0.2.0/24",
      "distance": 10,
      "metric": 5
    },
    {
      "id": "local-b",
      "prefix": "192.0.2.0/24",
      "distance": 10,
      "metric": 5
    }
  ],
  "destinations": [
    "192.0.2.8",
    "198.51.100.1",
    "2001:db8::1"
  ]
}
```

A deliberately simplified, offline route selection model. Only active routes in the destination address family participate. Longest prefix wins, then lowest administrative distance, then lowest metric. Equal-cost candidates are returned in ID order; the tool does not select an ECMP hash or model policy rules, route recursion, VRFs, next-hop reachability or vendor-specific behavior. Input prefixes and IDs may be sensitive; use documentation ranges in public examples. No network or routing settings are changed.

## License
MIT. See LICENSE.
