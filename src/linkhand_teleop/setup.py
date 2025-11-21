from setuptools import setup, find_packages
from glob import glob
import os
import sys

package_name = 'linkhand_teleop'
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
        ('share/ament_index/resource_index/packages', ['resource/linkhand_teleop']),
        ('share/linkhand_teleop', ['package.xml']),
        ('share/linkhand_teleop/launch', glob('launch/*.py')),
    ],
    install_requires=[
        'setuptools',
        'pyserial',
        'numpy'
    ],
    zip_safe=False,
    entry_points={
        'console_scripts': [
            'hand_control_node = linkhand_teleop.hand_control:main',
            'arm_control_node = linkhand_teleop.arm_control:main',
        ],
    },
)
