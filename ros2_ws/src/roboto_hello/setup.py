from setuptools import setup

package_name = 'roboto_hello'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='sharu1993',
    maintainer_email='dev@example.com',
    description='Hello-world node to check the Roboto-chan dev environment.',
    license='Proprietary',
    extras_require={'test': ['pytest']},
    entry_points={
        'console_scripts': [
            'hello_node = roboto_hello.hello_node:main',
        ],
    },
)
