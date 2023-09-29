from setuptools import setup, find_packages

PACKAGE = 'shenron_gantry'  # change this to match package name
NAME = f'ada_instruments.{PACKAGE}'

about = {}
with open(f'ada_instruments/{PACKAGE}/__about__.py') as fp:
    exec(fp.read(), about)

with open("README.md", "r") as fh:
    DESCRIPTION = fh.read()

INSTALL_REQUIRES = [
    'zaber-motion',
    'numpy',
]

EXTRA_REQUIRES = {
}
EXCLUDE_PACKAGES = [
]
PACKAGES = find_packages(exclude=EXCLUDE_PACKAGES)

setup(
    name=NAME,
    version=about["__version__"],
    install_requires=INSTALL_REQUIRES,
    extra_requires=EXTRA_REQUIRES,
    # namespace_packages=['ada_instruments'],
    packages=PACKAGES,
    # package_data={'': ['M4_API/Bruker.API.M464.dll']},
    zip_safe=False,
)
