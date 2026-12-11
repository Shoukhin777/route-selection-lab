# Created and owned by Shoukhin.
import unittest
from tool import RoutingTable,evaluate
def route(name,prefix,distance=10,metric=0,**kw):
    return dict(id=name,prefix=prefix,distance=distance,metric=metric,**kw)
class Tests(unittest.TestCase):
    def test_prefix_beats_distance(self):
        t=RoutingTable([route("default","0.0.0.0/0",1),route("specific","192.0.2.0/24",200)])
        self.assertEqual(t.lookup("192.0.2.1")["routes"][0]["id"],"specific")
        self.assertEqual(t.lookup("198.51.100.1")["routes"][0]["id"],"default")
    def test_distance_then_metric(self):
        t=RoutingTable([route("a","192.0.2.0/24",10,1),route("b","192.0.2.0/24",5,100),route("c","192.0.2.0/24",5,10)])
        self.assertEqual(t.lookup("192.0.2.5")["routes"][0]["id"],"c")
    def test_equal_cost(self):
        t=RoutingTable([route("z","192.0.2.0/24"),route("a","192.0.2.0/24"),route("lower","192.0.2.0/24",20)])
        self.assertEqual([r["id"] for r in t.lookup("192.0.2.1")["routes"]],["a","z"])
    def test_ipv6_family(self):
        t=RoutingTable([route("v4","0.0.0.0/0"),route("v6","2001:db8::/32")])
        self.assertEqual(t.lookup("2001:db8::8")["routes"][0]["id"],"v6")
        self.assertFalse(t.lookup("2001:db9::1")["matched"])
    def test_inactive(self):
        t=RoutingTable([route("a","192.0.2.0/24",active=False)])
        self.assertFalse(t.lookup("192.0.2.1")["matched"])
    def test_invalid(self):
        for routes in (None,[route("a","192.0.2.1/24")],[route("a","192.0.2.0/24",True)],[route("a","192.0.2.0/24")]*2,[route("a","192.0.2.0/24",active=1)]):
            with self.assertRaises(ValueError): RoutingTable(routes)
        with self.assertRaises(ValueError): RoutingTable([]).lookup("invalid")
    def test_scenario(self):
        self.assertEqual(evaluate({"routes":[],"destinations":["192.0.2.1"]}),[{"destination":"192.0.2.1","matched":False,"routes":[]}])
