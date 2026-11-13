import unittest
mode = input()
def total(values):
    return 1 if mode == "bug" and not values else sum(values)
class TestTotal(unittest.TestCase):
    def test_totals(self):
        pass  # TODO
suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestTotal)
print(suite.run(unittest.TestResult()).wasSuccessful())
