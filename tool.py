# Created and owned by Shoukhin.
"""Evaluate a simplified static routing table without network access."""
import argparse
import ipaddress
import json

def _nonnegative(value, field, maximum):
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError("invalid " + field)
    return value

class RoutingTable:
    def __init__(self, routes):
        if not isinstance(routes, list):
            raise ValueError("routes must be a list")
        self._routes = []
        ids = set()
        for route in routes:
            if not isinstance(route, dict):
                raise ValueError("route must be an object")
            name = route.get("id")
            if not isinstance(name, str) or not name.strip() or name in ids:
                raise ValueError("route IDs must be unique and nonempty")
            prefix = route.get("prefix")
            if not isinstance(prefix, str) or "/" not in prefix or "%" in prefix:
                raise ValueError("canonical CIDR prefix required")
            net = ipaddress.ip_network(prefix, strict=True)
            distance = _nonnegative(route.get("distance"), "distance", 255)
            metric = _nonnegative(route.get("metric"), "metric", 2**32-1)
            active = route.get("active", True)
            if type(active) is not bool:
                raise ValueError("active must be a boolean")
            ids.add(name)
            if active:
                self._routes.append(((-net.prefixlen, distance, metric), name, net))
        self._routes.sort(key=lambda r:(r[0],r[1]))

    def lookup(self, destination):
        if not isinstance(destination,str) or "%" in destination:
            raise ValueError("unscoped IP address required")
        addr = ipaddress.ip_address(destination)
        best = None
        winners = []
        for rank,name,net in self._routes:
            if best is not None and rank > best:
                break
            if net.version == addr.version and addr in net:
                best = rank
                winners.append({"id":name,"prefix":str(net),"distance":rank[1],"metric":rank[2]})
        return {"destination":str(addr),"matched":bool(winners),"routes":winners}

def evaluate(scenario):
    if not isinstance(scenario,dict) or not isinstance(scenario.get("destinations"),list):
        raise ValueError("scenario requires routes and destinations")
    table=RoutingTable(scenario.get("routes"))
    return [table.lookup(d) for d in scenario["destinations"]]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("file")
    a=p.parse_args()
    try:
        with open(a.file,encoding="utf-8") as f:
            result=evaluate(json.load(f))
        print(json.dumps(result,indent=2))
    except (OSError,ValueError):
        p.error("invalid routing scenario")
if __name__=="__main__":
    main()
