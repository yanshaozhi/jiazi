from setuptools import setup, find_packages

setup(
    name="jiazi",
    version="1.0.0",
    description="A fast database operation library inspired by JFinal ActiveRecord, supporting SQLite and MySQL",
    long_description=open("README.md", "r", encoding="utf-8").read(),
    long_description_content_type="text/markdown",
    author="PyDB Team",
    author_email="pydb@example.com",
    url="https://github.com/example/pydb-activerecord",
    license="MIT",
    packages=["jiazi"],
    package_dir={"jiazi": "jiazi/jiazi"},
    install_requires=[
        "pymysql>=1.0.0",
    ],
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Database",
    ],
    python_requires=">=3.8",
)