"""Setup script for the workflow project."""
from setuptools import setup, find_packages

setup(
    name="ragdata-workflow",
    version="1.0.0",
    description="RAG Data Processing Workflow",
    author="Your Name",
    packages=find_packages(),
    install_requires=[
        "python-dotenv==1.0.0",
        "requests==2.31.0",
        "pydantic==2.5.0",
        "pydantic-settings==2.1.0",
        "google-api-python-client==2.108.0",
        "google-auth-httplib2==0.1.1",
        "google-auth-oauthlib==1.1.0",
        "pandas==2.1.4",
        "openpyxl==3.1.2",
        "PyPDF2==3.0.1",
        "pdfplumber==0.10.3",
        "supabase==2.3.0",
        "openai==1.6.1",
        "httpx==0.25.2",
        "loguru==0.7.2",
    ],
    python_requires=">=3.8",
)

