"""
setup.py - Configuración de instalación de PyQuality
=====================================================
Permite instalar el paquete con: pip install -e .
"""
from setuptools import setup, find_packages

setup(
    name="pyquality",
    version="1.0.0",
    description="Sistema de Análisis de Calidad de Software para Python y JavaScript",
    author="PyQuality Team",
    packages=find_packages(),
    package_data={
        "pyquality": ["config/default_config.json"],
    },
    install_requires=[
        "flask>=2.3.0",
    ],
    entry_points={
        "console_scripts": [
            "pyquality=pyquality.cli:main",
        ],
    },
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "License :: OSI Approved :: MIT License",
    ],
)
