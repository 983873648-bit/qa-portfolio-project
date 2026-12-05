"""统一启动入口：python run.py"""
import os
import sys

import pytest


def main():
    os.makedirs("reports/allure-results", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    code = pytest.main(["-v", "--alluredir=reports/allure-results"])
    sys.exit(code)


if __name__ == "__main__":
    main()
