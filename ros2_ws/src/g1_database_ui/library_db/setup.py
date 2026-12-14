import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'library_db'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'data', 'seed'), glob('data/seed/*.csv')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Elizabeth Jaison',
    maintainer_email='elizabethjaison9@gmail.com',
    description='G1 book database and the find_book service',
    license='Apache-2.0',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            # Teammates add one line each, e.g.
            # 'db_node = library_db_ros.db_node:main',
        ],
    },
)
