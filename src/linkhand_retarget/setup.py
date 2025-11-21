from setuptools import setup, find_packages
import os
import sys

package_name = 'linkhand_retarget'
script_dir = os.path.join(sys.prefix, 'lib', package_name)

def package_files(relative_dir):
    files = []
    base_dir = os.path.join(package_name, relative_dir)
    if not os.path.isdir(base_dir):
        return files
    for path, _, filenames in os.walk(base_dir):
        for filename in filenames:
            file_path = os.path.join(path, filename)
            files.append(os.path.relpath(file_path, package_name))
    return files

extra_data = []
for folder in ('assets', 'config', 'models', 'dex_retargeting'):
    extra_data.extend(package_files(folder))

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(include=[package_name, f"{package_name}.*"]),
    options={
        'install': {'install_scripts': script_dir},
        'develop': {'script_dir': script_dir},
    },
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/linkhand_retarget']),
        ('share/linkhand_retarget', ['package.xml'])
    ],
    package_data={package_name: extra_data},
    include_package_data=True,
    install_requires=[
        'setuptools',
        'fastapi',
        'uvicorn',
        'pydantic',
        'numpy'
    ],
    zip_safe=False,
    entry_points={
        'console_scripts': [
            'handretarget_node = linkhand_retarget.handretarget:main'
        ],
    },
)
