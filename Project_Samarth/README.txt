
Project Samarth - Complete Package
=================================

Files:
- app.py : Flask web application
- templates/index.html : simple UI
- static/style.css : minimal styling
- project_samarth_notebook.ipynb : analysis notebook
- climate_change_impact_on_agriculture_2024.csv : dataset

How to run:
1. Ensure Python 3.8+ is installed.
2. (Optional) create and activate a virtualenv.
3. Install dependencies:
   pip install flask pandas scipy matplotlib
4. Run the app:
   python app.py
5. Open http://127.0.0.1:5000 in your browser.
6. Paste a demo question (see templates listed on the page) and press Ask.

Notes:
- The app returns text summaries and shows charts for trend+correlation queries.
- All outputs include provenance (file name and years used).
- For submission, record a 2-minute Loom showing the app and the notebook outputs.
