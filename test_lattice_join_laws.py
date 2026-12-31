"""Property check: lattice.join obeys the merge laws on canonical states.

Seeded and stdlib-only. A refused merge (ValueError) is an outcome too:
both sides of each law must agree on it.
"""
import json
import random
import unittest

from lattice import join


def state(r):
    return {"identity": "PID1", "origin": ["o"],
            "history": ["h1", "h2", "h3"][:r.randint(0, 3)],
            "data": {k: r.randint(0, 1) for k in r.sample("abc", r.randint(0, 2))},
            "capabilities": sorted(r.sample("xyz", r.randint(0, 3)))}


def outcome(f):
    try:
        return json.dumps(f(), sort_keys=True)
    except ValueError:
        return "REFUSED"


class JoinLawTests(unittest.TestCase):
    def test_idempotent_commutative_associative(self):
        r = random.Random(1)
        for i in range(500):
            a, b, c = state(r), state(r), state(r)
            with self.subTest(i=i):
                self.assertEqual(outcome(lambda: join(a, a)), outcome(lambda: a))
                self.assertEqual(outcome(lambda: join(a, b)), outcome(lambda: join(b, a)))
                self.assertEqual(outcome(lambda: join(join(a, b), c)),
                                 outcome(lambda: join(a, join(b, c))))


if __name__ == "__main__":
    unittest.main()
