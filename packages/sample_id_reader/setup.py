from setuptools import setup

PACKAGE = 'ada_instruments.sample_id_reader'  # Update the package name to match the #egg fragment
NAME = PACKAGE

with open('README.md', 'r') as in_file:
    long_description = in_file.read()

setup(
   name=NAME,
   version='0.3.2',
   description='A module used for generating unique QR codes and reading them.',
   long_description=long_description,
   author='Elija de Hoog',
   author_email='elija@berlinguettegroup.com',
   packages=[PACKAGE],
   install_requires=['opencv-python==4.7.0.72', 'mysql-connector-python==8.1.0'],
)
