import unittest
from dataclasses import replace
from atlas_sim import *
class Tests(unittest.TestCase):
    def setUp(self):self.c=Config(dwell=2,max_hold=5);self.tx=Transaction("x",0,"A",85000,True,True,False,False)
    def test_invariant(self):
        for p in POLICIES:self.assertEqual(Engine(p,self.c,[],None).submit(replace(self.tx,approval_ok=False),0).state,"DENIED")
    def test_idempotency(self):
        e=Engine("scoped",self.c,[],None);d=e.submit(self.tx,0);self.assertIs(d,e.submit(self.tx,0));self.assertEqual(len(e.pending),1)
        with self.assertRaises(ValueError):e.submit(replace(self.tx,amount=10),0)
    def test_delayed_alert(self):
        e=Engine("scoped",self.c,[Alert("A",1,4)],None);d=e.submit(replace(self.tx,review_adverse=True),0)
        e.tick(1);e.tick(2);self.assertEqual(d.state,"DENIED")
    def test_unrelated_scope(self):
        tx=replace(self.tx,amount=15000);a=[Alert("B",0,4)]
        self.assertEqual(Engine("scoped",self.c,a,None).submit(tx,0).state,"EXECUTED")
        self.assertEqual(Engine("blanket",self.c,a,None).submit(tx,0).state,"HELD")
    def test_outage_fails_closed(self):
        e=Engine("scoped",self.c,[],(0,10));d=e.submit(self.tx,0)
        for t in range(1,11):e.tick(t)
        self.assertEqual(d.state,"EXPIRED")
    def test_clearance(self):
        e=Engine("scoped",self.c,[Alert("A",0,4)],None);d=e.submit(self.tx,0)
        e.tick(2);self.assertEqual(d.state,"HELD");e.tick(4);self.assertEqual(d.state,"EXECUTED")
    def test_no_oracle(self):
        a=Sample(self.tx,True);b=Sample(self.tx,False)
        self.assertEqual(simulate([a],[],None,"scoped",self.c).timeline,simulate([b],[],None,"scoped",self.c).timeline)
    def test_equal_review(self):
        tx=replace(self.tx,signal=True,review_adverse=True,amount=15000)
        for p in ("reactive","scoped","blanket"):
            e=Engine(p,self.c,[],None);d=e.submit(tx,0);e.tick(0);self.assertEqual(d.state,"DENIED")
if __name__=="__main__":unittest.main()
