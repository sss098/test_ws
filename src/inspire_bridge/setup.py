from setuptools import setup, find_packages
import os
import sys

package_name = 'inspire_bridge'
script_dir = os.path.join(sys.prefix, 'lib', package_name)

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(include=[package_name, f"{package_name}.*"]),
    options={
        'install': {'install_scripts': script_dir},
        'develop': {'script_dir': script_dir},
    },
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/inspire_bridge']),
        ('share/inspire_bridge', ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=False,
    entry_points={
        'console_scripts': [
            'hand_bridge_node = inspire_bridge.hand_bridge:main',
        ],
    },
)
