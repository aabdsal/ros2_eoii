from setuptools import find_packages, setup

package_name = 'elevator_control'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='aliabdelhamid',
    maintainer_email='aabdsal@upv.edu.es',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            "call_elevator = elevator_control.call_elevator:main",
            "run_elevator = elevator_control.run_elevator:main",
            "run_monitor = elevator_control.run_monitor:main"
        ],
    },
)
