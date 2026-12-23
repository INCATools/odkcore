# odkcore - Ontology Development Kit Core
# Copyright © 2026 ODK Developers
#
# This file is part of the ODK Core project and distributed under the
# terms of a 3-clause BSD license. See the LICENSE file in that project
# for the detailed conditions.

import tempfile
import unittest
from pathlib import Path
from typing import List, Optional

from incatools.odk.config import load_config
from incatools.odk.model import OntologyProject, ReportConfig
from incatools.odk.template import Generator

DEFAULT_CHECKS: List[str] = ReportConfig().custom_sparql_checks or []


class TestReportDefaults(unittest.TestCase):
    """Test the default SPARQL checks with and without a report section."""

    def load(self, config: Optional[str]) -> OntologyProject:
        if config is None:
            return load_config()
        with tempfile.TemporaryDirectory() as tmpdir:
            config_file = Path(tmpdir) / "test-odk.yaml"
            config_file.write_text("id: test\n" + config)
            return load_config(str(config_file))

    def get_checks(self, project: OntologyProject) -> List[str]:
        makefile = Generator(project).generate_from_name("src/ontology/Makefile")
        for line in makefile.splitlines():
            if line.startswith("SPARQL_VALIDATION_CHECKS ="):
                return line.split("=", 1)[1].split()
        self.fail("No SPARQL_VALIDATION_CHECKS in the Makefile")

    def get_installed_checks(self, project: OntologyProject) -> List[str]:
        pack = Generator(project).generate_from_name("_dynamic_sparql")
        prefix = "^^^ src/sparql/"
        suffix = "-violation.sparql"
        return [
            line[len(prefix) : -len(suffix)]
            for line in pack.splitlines()
            if line.startswith(prefix) and line.endswith(suffix)
        ]

    def test_no_report_section(self) -> None:
        """Test the default checks when there is no report section."""

        project = self.load(None)
        self.assertEqual(DEFAULT_CHECKS, self.get_checks(project))
        self.assertCountEqual(DEFAULT_CHECKS, self.get_installed_checks(project))

    def test_report_section_without_checks(self) -> None:
        """Test the default checks when the report section does not list any."""

        for section in ["robot:\n  report:\n", "robot_report:\n"]:
            project = self.load(section + "    fail_on: ERROR\n")
            checks = self.get_checks(project)
            self.assertIn("dc-properties", checks)
            self.assertEqual(DEFAULT_CHECKS, checks)
            self.assertCountEqual(DEFAULT_CHECKS, self.get_installed_checks(project))

    def test_explicit_checks(self) -> None:
        """Test that an explicit list of checks is used as is."""

        project = self.load(
            "robot:\n"
            "  report:\n"
            "    custom_sparql_checks:\n"
            "      - iri-range\n"
            "      - taxon-range\n"
        )
        self.assertEqual(["iri-range", "taxon-range"], self.get_checks(project))
        self.assertCountEqual(
            ["iri-range", "taxon-range"], self.get_installed_checks(project)
        )

    def test_empty_checks(self) -> None:
        """Test that an explicit empty list of checks is used as is."""

        project = self.load("robot:\n  report:\n    custom_sparql_checks: []\n")
        self.assertEqual([], self.get_checks(project))
        self.assertEqual([], self.get_installed_checks(project))
