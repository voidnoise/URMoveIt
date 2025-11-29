from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'paint_robot_controller'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        # Install launch files
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
        # Install config files
        ('share/' + package_name + '/config', glob('config/*.yaml')),
        # Include package.xml
        ('share/' + package_name, ['package.xml']),
        # Include rviz config
        ('share/' + package_name + '/config', glob('config/*.rviz')),
    ],
    install_requires=['setuptools','pymoveit2'],
    zip_safe=True,
    maintainer='Ben Winstone',
    maintainer_email='voidnoise@gmail.com',
    description='Paint Robot Controller - WIP',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
        ],
    },
)
