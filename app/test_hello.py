import unittest
from ml_classifier import classify_intent

class TestClassifyIntent(unittest.TestCase):
    def test_classify_intent(self):
        result = classify_intent("Hello, how can I help you?")
        self.assertIsNotNone(result)

if __name__ == '__main__':
    unittest.main()