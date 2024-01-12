from setuptools import setup, find_packages

PACKAGE = 'vial_tower'
NAME = f'ada_instruments.{PACKAGE}'

about = {}
with open(f'ada_instruments/{PACKAGE}/__about__.py') as fp:
    exec(fp.read(), about)

with open("README.md", "r") as fh:
    DESCRIPTION = fh.read()

INSTALL_REQUIRES = [
    'pyserial'
]

EXTRA_REQUIRES = {
}

EXCLUDE_PACKAGES = [
]

PACKAGES = find_packages(exclude=EXCLUDE_PACKAGES)

setup(
    name=NAME,
    version=about["__version__"],
    description='A module used for querying the statuses of the limit switches connected to each vial tower.',
    install_requires=INSTALL_REQUIRES,
    extra_requires=EXTRA_REQUIRES,
    namespace_packages=['ada_instruments'],
    packages=PACKAGES,
    author='Elija de Hoog',
    author_email='elija@berlinguettegroup.com',
)
