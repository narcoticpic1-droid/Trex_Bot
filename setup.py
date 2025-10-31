#!/usr/bin/env python3
"""
setup.py for trex-analyzer

Provides packaging metadata and install requirements reference to requirements.txt.
"""

from setuptools import setup, find_packages
from pathlib import Path

HERE = Path(__file__).parent
README = (HERE / "docs" / "README.md").read_text() if (HERE / "docs" / "README.md").exists() else ""
VERSION = (HERE / "VERSION").read_text().strip() if (HERE / "VERSION").exists() else "0.0.1"

def parse_requirements(path="requirements.txt"):
    reqs = []
    p = HERE / path
    if not p.exists():
        return reqs
    for line in p.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line.startswith("-e"):
            continue
        reqs.append(line)
    return reqs

setup(
    name="trex-analyzer",
    version=VERSION,
    description="T-Rex Crypto Analyzer - advanced crypto signal and execution system",
    long_description=README,
    long_description_content_type="text/markdown",
    author="T-Rex Team",
    packages=find_packages(exclude=("tests", "docs", "scripts")),
    include_package_data=True,
    install_requires=parse_requirements("requirements.txt"),
    python_requires=">=3.8",
    entry_points={
        "console_scripts": [
            "trex-analyzer=main:main",
            "trex-setup=scripts.setup_database:main",
            "trex-deploy=scripts.deployment:main"
        ]
    },
    classifiers=[
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License"
    ]
)
