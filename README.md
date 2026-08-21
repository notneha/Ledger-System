# 🎓 AI-Powered School Ledger & Financial Analytics System

An automated, end-to-end accounting pipeline that ingests raw, unstructured school log entries, uses **Google Gemini 2.5 Flash** with **Pydantic Structured Outputs** to convert them into standard ledger records, and computes real-time running balances in Pakistani Rupees (PKR) through an interactive **Streamlit** financial dashboard.

---

## 🌟 Key Features

* **LLM Structured Extraction:** Leverages `gemini-2.5-flash` with strict schema validation (`Pydantic`) to extract dates, categories, transaction types, and exact PKR monetary values from unformatted transaction logs.
* **Deterministic Accounting Engine:** Automatically categorizes entries into incoming credits (payments, grants, stipends) and outgoing debits (fees, charges, fines) to calculate net financial impact and running balances.
* **Interactive Financial Dashboard:** Built with Streamlit to display key metrics (Total Credits, Total Debits, Net Surplus/Deficit), category-level filtering, and one-click CSV report exports.
* **Format-Resilient Architecture:** Normalizes non-standard dates (YYYY-MM-DD conversion) and handles currency string cleaning dynamically.

---

## 📁 Repository Structure

```text
├── app.py                   # Streamlit web dashboard interface
├── main.py                  # Core backend pipeline (Gemini extraction & calculations)
├── data/                    # Processed CSV outputs
│   └── processed_educational_ledger.csv
├── raw_school_ledger_logs.csv  # Input raw transaction logs
├── .env.example             # Environment variable template
├── requirements.txt         # Required Python dependencies
└── README.md                # Project documentation
