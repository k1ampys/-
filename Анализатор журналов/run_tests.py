import subprocess
import sys

print("Запуск тестов и создание HTML отчетов")
subprocess.run([
    sys.executable, "-m", "pytest", "test_analyzer.py",
    "--cov=analyzer",
    "--cov-report=html:htmlcov",
    "--html=report.html", "--self-contained-html"
])