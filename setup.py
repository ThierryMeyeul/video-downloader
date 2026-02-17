from setuptools import setup, find_packages

setup(
    name="youtube-downloader",
    version="1.0.0",
    author="Votre Nom",
    description="Application de téléchargement vidéo avec yt-dlp",
    packages=find_packages(),
    install_requires=[
        "yt-dlp>=2024.4.9",
        "customtkinter>=5.2.2",
        "Pillow>=10.0.0",
        "python-dotenv>=1.0.0",
    ],
    entry_points={
        "console_scripts": [
            "youtube-downloader=src.main:main",
        ],
    },
    python_requires=">=3.8",
)