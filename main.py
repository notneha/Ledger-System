import os
import json
import pandas as pd
from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List, Literal

# Load environment variables
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
if not api_key or api_key == "your_gemini_api_key_here":
    raise ValueError("Please set a valid GEMINI_API_KEY in your .env file.")

# Initialize Gemini Client
client = genai.Client(api_key=api_key)


# Pydantic Schema for Structured JSON Extraction
class LedgerEntry(BaseModel):
    log_id: str = Field(description="The Log_ID provided in the input, e.g., RAW-001")
    date: str = Field(description="Extracted date in YYYY-MM-DD format, or 'Unknown' if missing")
    description: str = Field(description="Short concise summary of the transaction")
    category: str = Field(
        description="Category e.g., Tuition, Scholarship, Transport, Canteen, Library Fine, Science Lab, Sports, Activity Fee, Prefect Allowance"
    )
    transaction_type: Literal["Credit", "Debit"] = Field(
        description="Credit if money incoming/paid/scholarship/grant/refund/stipend; Debit if fee/charge/billed/fine"
    )
    amount: float = Field(description="Numerical monetary value in PKR without currency symbols")


class LedgerExtractionBatch(BaseModel):
    transactions: List[LedgerEntry]


def resolve_input_path(custom_path: str = None) -> str:
    """Finds the raw log CSV file across common candidate paths."""
    candidate_paths = [
        custom_path,
        "raw_school_ledger_logs.csv",
        "data/logs.csv",
        "logs.csv",
        "data/raw_school_ledger_logs.csv",
    ]
    for path in candidate_paths:
        if path and os.path.exists(path):
            return path
    raise FileNotFoundError("Could not locate raw log CSV file. Please ensure raw_school_ledger_logs.csv exists.")


def process_ledger_logs(input_csv_path: str = None):
    os.makedirs("data", exist_ok=True)
    csv_file = resolve_input_path(input_csv_path)

    print(f"Reading raw school transaction logs from: {csv_file}")
    raw_df = pd.read_csv(csv_file)

    formatted_logs = "\n".join(
        [f"ID: {row['Log_ID']} | Text: {row['Raw_Log_Entry']}" for _, row in raw_df.iterrows()]
    )

    total_logs = len(raw_df)
    prompt = f"""
    You are an expert AI School Accounting Assistant.
    Extract structured ledger entries from all {total_logs} raw school logs provided below.
    DO NOT skip any log item. Match each log item exactly to its corresponding log_id.

    For each entry, extract:
    - log_id (e.g. RAW-001)
    - date (standardized to YYYY-MM-DD format)
    - description
    - category
    - transaction_type ('Credit' or 'Debit')
    - amount (float value in PKR)

    RAW LOGS ({total_logs} TOTAL):
    {formatted_logs}
    """

    print("Sending raw logs to Google Gemini for structured extraction...")
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=LedgerExtractionBatch,
            temperature=0.0
        ),
    )

    if not response.text:
        raise ValueError("Received an empty response from Gemini API.")

    extracted_data = LedgerExtractionBatch.model_validate_json(response.text)
    data_dicts = [item.model_dump() for item in extracted_data.transactions]
    ledger_df = pd.DataFrame(data_dicts)

    # Financial Ledger Calculations
    ledger_df["Credit_Amount"] = ledger_df.apply(
        lambda r: r["amount"] if r["transaction_type"] == "Credit" else 0.0, axis=1
    )
    ledger_df["Debit_Amount"] = ledger_df.apply(
        lambda r: r["amount"] if r["transaction_type"] == "Debit" else 0.0, axis=1
    )

    ledger_df["Net_Impact"] = ledger_df["Credit_Amount"] - ledger_df["Debit_Amount"]
    ledger_df["Running_Balance"] = ledger_df["Net_Impact"].cumsum()

    output_path = "data/processed_educational_ledger.csv"
    ledger_df.to_csv(output_path, index=False)
    print(f"\nExtraction complete! Clean school ledger saved to {output_path}")

    # Terminal Report Display
    print("\n" + "=" * 80)
    print("                      FULL SCHOOL ITEMIZED BALANCE SHEET (PKR)")
    print("=" * 80)
    pd.set_option("display.max_rows", None)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 1000)

    display_cols = ["log_id", "date", "category", "transaction_type", "Credit_Amount", "Debit_Amount", "Running_Balance"]
    print(ledger_df[display_cols].to_string(index=False))

    total_credits = ledger_df["Credit_Amount"].sum()
    total_debits = ledger_df["Debit_Amount"].sum()
    final_balance = ledger_df["Running_Balance"].iloc[-1]

    print("\n" + "=" * 80)
    print("                                SUMMARY")
    print("=" * 80)
    print(f"Total Transactions Processed: {len(ledger_df)}")
    print(f"Total Credits (+):           Rs. {total_credits:,.2f}")
    print(f"Total Debits  (-):           Rs. {total_debits:,.2f}")
    print(f"Final Balance Remaining:     Rs. {final_balance:,.2f}")
    print("=" * 80 + "\n")

    return ledger_df


if __name__ == "__main__":
    process_ledger_logs()