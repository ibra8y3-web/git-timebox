from setuptools import setup, find_packages

setup(
    name="git-timebox",
    version="0.2.4",
    description="Run any Git commit in isolated environment - supports legacy repos",
    packages=find_packages(),
    install_requires=[
        "click>=8.0",
        "tomli>=2.0",
        "pyyaml>=6.0",
        "rich>=13.0",
        "packaging>=23.0"
    ],
    entry_points={
        "console_scripts": [
            "timebox=cli.timebox:cli"
        ]
    },
    python_requires=">=3.8",
)
