# odkcore - Ontology Development Kit Core
# Copyright © 2026 ODK Developers
#
# This file is part of the ODK Core project and distributed under the
# terms of a 3-clause BSD license. See the LICENSE file in that project
# for the detailed conditions.

import os
import unittest
from unittest.mock import MagicMock, patch

from incatools.odk.model import OntologyProject
from incatools.odk.template import Generator


class TestUpdateImportDeclarations(unittest.TestCase):
    """A test case for the update_import_declarations method."""

    def get_command(self, edit_format: str) -> str:
        project = OntologyProject(id="xxx", edit_format=edit_format)
        with (
            patch.dict(os.environ),
            patch("incatools.odk.template.runcmd") as runcmd,
        ):
            assert isinstance(runcmd, MagicMock)
            Generator(project).update_import_declarations()
            runcmd.assert_called_once()
            cmd = runcmd.call_args.args[0]
            assert isinstance(cmd, str)
            return cmd

    def test_owl_edit_format(self) -> None:
        """Test that an -edit.owl file is written back in OFN."""

        cmd = self.get_command("owl")
        self.assertIn(" -i xxx-edit.owl ", cmd)
        self.assertTrue(cmd.endswith(" convert -f ofn -o xxx-edit.owl"))

    def test_ofn_edit_format(self) -> None:
        """Test that an -edit.ofn file is written back to itself in OFN."""

        cmd = self.get_command("ofn")
        self.assertIn(" -i xxx-edit.ofn ", cmd)
        self.assertTrue(cmd.endswith(" convert -f ofn -o xxx-edit.ofn"))

    def test_obo_edit_format(self) -> None:
        """Test that an -edit.obo file is written back in OBO."""

        cmd = self.get_command("obo")
        self.assertIn(" -i xxx-edit.obo ", cmd)
        self.assertTrue(cmd.endswith(" convert --check false -o xxx-edit.obo"))
