"""Compiles the translations while the package is built, so every installation gets the .mo files."""

from pathlib import Path

from setuptools import setup
from setuptools.command.build_py import build_py


class BuildWithTranslations(build_py):
    def run(self):
        from babel.messages.mofile import write_mo
        from babel.messages.pofile import read_po

        for po_path in Path(__file__).parent.glob('seatmap_pro/locale/*/LC_MESSAGES/django.po'):
            with po_path.open('rb') as po_file:
                catalog = read_po(po_file)
            with po_path.with_suffix('.mo').open('wb') as mo_file:
                write_mo(mo_file, catalog)
        super().run()


setup(cmdclass={'build_py': BuildWithTranslations})
