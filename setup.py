"""
Setup configuration for Agent Security Toolkit
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="agent-security",
    version="0.1.0",
    author="Cognio AI Lab",
    author_email="dev@cogniolab.com",
    description="Production-grade security framework for AI agents",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/cogniolab/agent-security",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Topic :: Security",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
    ],
    python_requires=">=3.9",
    install_requires=[
        "pydantic>=2.0.0",
        "pyyaml>=6.0",
    ],
    extras_require={
        "openai": ["openai>=1.0.0"],
        "anthropic": ["anthropic>=0.18.0"],
        "langchain": ["langchain>=0.1.0"],
        "ml": [
            "transformers>=4.30.0",
            "torch>=2.0.0",
        ],
        "all": [
            "openai>=1.0.0",
            "anthropic>=0.18.0",
            "langchain>=0.1.0",
            "transformers>=4.30.0",
            "torch>=2.0.0",
        ],
        "dev": [
            "pytest>=7.0.0",
            "pytest-asyncio>=0.21.0",
            "black>=23.0.0",
            "mypy>=1.0.0",
            "ruff>=0.1.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "agent-security=agent_security.cli:main",
        ],
    },
    keywords="ai security agents llm prompt-injection pii-detection rate-limiting audit-logging compliance",
    project_urls={
        "Bug Reports": "https://github.com/cogniolab/agent-security/issues",
        "Source": "https://github.com/cogniolab/agent-security",
        "Documentation": "https://github.com/cogniolab/agent-security#readme",
    },
)
