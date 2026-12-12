# Inventory Management — Assignment 5 Solver

A Streamlit application for entering data and reviewing worked calculations for four inventory-management problems.

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`).

## Deploy to Streamlit Community Cloud

1. Push this project directory to a GitHub repository.
2. In Streamlit Community Cloud, create an app from that repository.
3. Set the app's main file path to `app.py`.
4. Deploy. Cloud installs the packages listed in `requirements.txt`.

No project-local virtual environment, VS Code configuration, or local absolute paths are required for deployment. Do not commit credentials or `.streamlit/secrets.toml`.

## Project structure

```text
.
├── app.py
├── calculations/
│   ├── __init__.py
│   ├── formatting.py
│   ├── problem1.py
│   ├── problem2.py
│   ├── problem3.py
│   └── problem4.py
├── .streamlit/
│   └── config.toml
├── demand_template.xlsx
├── requirements.txt
├── ASSIGNMENT_5_EXAM_REVIEW.md
└── README.md
```

- `app.py`: Streamlit interface and input handling.
- `calculations/`: calculation functions used by the interface.
- `.streamlit/config.toml`: app theme and server settings.
- `demand_template.xlsx`: optional example workbook for the Excel demand-upload workflow.
- `ASSIGNMENT_5_EXAM_REVIEW.md`: study notes and worked-solution reference; retained separately from the application code.

## Input options

- Enter values manually. Numeric fields accept arithmetic expressions such as `5^2` or `(100+50)/3`.
- For demand input, upload an `.xlsx` or `.csv` file containing a numeric `demand` column, or another numeric column.

## Dependencies

Runtime dependencies are listed in `requirements.txt`. The Excel upload workflow uses `openpyxl` through pandas.

## Important calculation note

The application contains the current implementations for Problems 1–4. The exam-review document is retained as a separate reference and should not be treated as an automated verification report. In particular, confirm any disputed textbook interpretation or numerical result against the assignment handout, textbook, and worked solution before relying on it for submission.
