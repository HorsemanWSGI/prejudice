import os
from setuptools import setup, find_packages

version = "0.2"

install_requires = [
]

test_requires = [
    'pytest',
]


setup(
    name='prejudice',
    version=version,
    author='Souheil CHELFOUH',
    author_email='trollfot@gmail.com',
    url='https://github.com/HorsemanWSGI/prejudice',
    download_url='http://pypi.python.org/pypi/prejudice',
    description='Python predicate/guard/validation system.',
    long_description=(open("README.rst").read() + "\n" +
                      open(os.path.join("docs", "HISTORY.rst")).read()),
    license='ZPL',
    classifiers=[
        'Environment :: Web Environment',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: Zope Public License',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3.14',
        'Programming Language :: Python :: 3.15',
        'Typing :: Typed',
    ],
    packages=find_packages('src'),
    package_dir={'': 'src'},
    package_data={'prejudice': ['py.typed']},
    include_package_data=True,
    zip_safe=False,
    python_requires='>=3.11',
    install_requires=install_requires,
    extras_require={
        'test': test_requires,
    },
)
