"""Entry point for the Business Intelligence Platform project.

This file coordinates the end-to-end workflow for synthetic data generation,
cleaning, SQL loading, analysis, and reporting.
"""

from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent


def main() -> None:
    """Run the project workflow.

    The workflow is modular. Each module can be executed independently.
    """
    print("Business Intelligence Platform initialized.")
    print(f"Project root: {PROJECT_ROOT}")


if __name__ == "__main__":
    main()
