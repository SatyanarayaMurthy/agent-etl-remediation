import unittest
from streamlit.testing.v1 import AppTest

class InterfaceTests(unittest.TestCase):
    def test_demo_and_invalid_input(self):
        app=AppTest.from_file("app.py").run(timeout=30)
        self.assertFalse(app.exception)
        app.button[0].click().run(timeout=30)
        self.assertFalse(app.exception)
        self.assertTrue(app.success)
        self.assertTrue(app.dataframe and app.json)
        app.text_area[0].set_value("{invalid").run(timeout=30)
        app.button[0].click().run(timeout=30)
        self.assertFalse(app.exception)
        self.assertTrue(app.error)
