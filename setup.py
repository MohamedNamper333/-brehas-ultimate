from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="brehas-ultimate",
    version="5.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="Professional hash cracking suite with GPU support",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/MohamedNamper333/brehas-ultimate",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Information Technology",
        "Topic :: Security",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "psutil>=5.9.0",
    ],
    extras_require={
        "gpu": ["pycuda>=2022.1"],
        "dev": ["pytest", "black", "flake8"],
    },
    entry_points={
        "console_scripts": [
            "brehas=brehas:main",
        ],
    },
)
