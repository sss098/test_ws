from setuptools import find_packages
from setuptools import setup

setup(
    name='inspire_interfaces',
    version='0.0.0',
    packages=find_packages(
        include=('inspire_interfaces', 'inspire_interfaces.*')),
)
