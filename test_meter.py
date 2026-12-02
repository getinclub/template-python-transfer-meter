import unittest
from meter import review_meter as review
from monitor import SAMPLES, EXPECTED


class MeterTests(unittest.TestCase):
    def check(self, samples, bits, rate, expected):
        got = review(samples, bits=bits, max_per_tick=rate)
        self.assertIs(type(got), tuple)
        self.assertTrue(got == expected, (got[:4], expected[:4]))
        for pair in got:
            self.assertIs(type(pair), tuple)
            self.assertIs(type(pair[0]), str)
            if pair[1] is not None:
                self.assertIs(type(pair[1]), int)

    def test_incident(self):
        self.check(SAMPLES, 8, 10, EXPECTED)

    def test_visible_wrap_unique(self):
        self.check(((8,"A",250),(9,"A",4)), 8, 10, (("ok",10),))

    def test_increasing_reading_can_be_ambiguous(self):
        self.check(((0,"A",4),(1,"A",14)), 8, 266, (("ambiguous",None),))

    def test_impossible_even_without_visible_wrap(self):
        self.check(((0,"A",4),(1,"A",14)), 8, 9, (("impossible",None),))

    def test_impossible_wrap(self):
        self.check(((0,"A",6),(3,"A",2)), 3, 1, (("impossible",None),))

    def test_immediately_below_ambiguity(self):
        self.check(((0,"A",4),(1,"A",14)), 8, 265, (("ok",10),))

    def test_multiple_additional_wraps(self):
        self.check(((1,"A",4),(21,"A",14)), 8, 100, (("ambiguous",None),))

    def test_stationary_and_hidden_full_turn(self):
        pair = ((0,"A",1),(1,"A",1))
        self.check(pair, 1, 0, (("ok",0),))
        self.check(pair, 1, 1, (("ok",0),))
        self.check(pair, 1, 2, (("ambiguous",None),))

    def test_reset_has_no_estimated_usage(self):
        self.check(((0,"A",0),(1,"a",255),(2,"A",0),(3,"A",0)), 8, 0,
                   (("reset",None),("reset",None),("ok",0)))

    def test_reset_beats_plausible_wrap(self):
        self.check(((2,"A",250),(3,"B",4)), 8, 10**12, (("reset",None),))

    def test_large_width_and_arbitrary_integer(self):
        limit = 1 << 64
        self.check(((0,"A",limit-1),(1,"A",0)), 64, limit, (("ok",1),))
        self.check(((0,"A",limit-1),(10**100,"A",0)), 64, 10**100, (("ambiguous",None),))

    def test_empty_single(self):
        self.check((), 1, 0, ())
        self.check(((0," ",1),), 1, 0, ())

    def test_validation_config_even_when_empty(self):
        class Child(int):
            pass
        for bits, rate in ((0,0),(65,0),(True,0),(1.,0),(Child(1),0),
                           (1,-1),(1,False),(1,1.),(1,Child(0))):
            with self.subTest(bits=bits,rate=rate), self.assertRaises(ValueError):
                review((), bits=bits, max_per_tick=rate)

    def test_malformed_batches_and_fields(self):
        class TupleChild(tuple):
            pass
        class IntChild(int):
            pass
        class StrChild(str):
            pass
        for bad in (None, [], TupleChild(), ((0,"A"),), ([0,"A",1],),
                    (TupleChild((0,"A",1)),), ((-1,"A",0),), ((True,"A",0),),
                    ((1.0,"A",0),), ((IntChild(0),"A",0),), ((0,"",0),),
                    ((0,None,0),), ((0,StrChild("A"),0),), ((0,"A",False),),
                    ((0,"A",1.0),), ((0,"A",IntChild(1)),), ((0,"A",-1),),
                    ((0,"A",256),)):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                review(bad, bits=8, max_per_tick=10)

    def test_global_ticks_including_resets(self):
        for samples in (((1,"A",0),(1,"B",0)), ((2,"A",0),(1,"A",0))):
            with self.subTest(samples=samples), self.assertRaises(ValueError):
                review(samples, bits=8, max_per_tick=10)

    def test_late_malformed_after_non_ok(self):
        for samples in (SAMPLES+((31,"A",256),), ((0,"A",0),(1,"A",40),(2,"",0))):
            with self.assertRaises(ValueError):
                review(samples, bits=8, max_per_tick=10)

    def test_preserve_every_adjacent_interval(self):
        samples = ((0,"A",2),(1,"A",3),(2,"A",3),(10,"A",3),(11,"B",2),(12,"B",0))
        self.check(samples, 2, 1, (("ok",1),("ok",0),("ambiguous",None),
                                   ("reset",None),("impossible",None)))
        self.check(samples, 2, 1, (("ok",1),("ok",0),("ambiguous",None),
                                   ("reset",None),("impossible",None)))
