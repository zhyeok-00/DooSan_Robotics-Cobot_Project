from setuptools import find_packages, setup

package_name = 'rokey'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    # Web UI 화면은 rokey/web/templates/*.html 로 분리되어 있어 함께 설치해야 한다.
    package_data={'rokey.web': ['templates/*.html']},
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Team SPIRAL BUCKS',
    maintainer_email='wodud4143@users.noreply.github.com',
    description=(
        'ROS 2 control and monitoring system for automated hand-drip coffee '
        'using a Doosan M0609 and OnRobot RG2.'
    ),
    license='MIT',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'web_ui = rokey.web_ui:main',
            'coffee_system = rokey.coffee_system:main',
        ],
    },
)
