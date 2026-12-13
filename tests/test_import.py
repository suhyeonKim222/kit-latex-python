from importlib import import_module
from unittest import TestCase


class PackageImportTest(TestCase):
    def test_package_import(self):
        package = import_module("kit_latex_python")
        self.assertEqual(package.__name__, "kit_latex_python")
