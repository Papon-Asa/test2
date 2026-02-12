import pandas as pd
from data_loader import load_data
from quality_audit import run_full_audit
from cleaning import perform_auto_clean
import os

def test_modules():
    print("--- Starting Verification ---")
    
    # 1. Test Data Loading
    file_path = "5_heart_2020.csv"
    if not os.path.exists(file_path):
        print(f"Error: {file_path} not found.")
        return
    
    df = pd.read_csv(file_path)
    print(f"Data Loaded: {len(df)} rows.")
    
    # 2. Test Audit
    print("\nRunning Audit...")
    audit_results = run_full_audit(df)
    print(f"Completeness Issues: {audit_results['Completeness']['total_missing']}")
    print(f"Accuracy Issues: {audit_results['Accuracy']['total_accuracy_issues']}")
    print(f"Consistency (Diabetic Unique): {audit_results['Consistency']['diabetic_unique_values']}")
    
    # 3. Test Cleaning
    print("\nRunning Automated Cleaning...")
    df_clean, messages = perform_auto_clean(df)
    for msg in messages:
        print(f"- {msg}")
    
    # 4. Verify Post-Clean Audit
    print("\nVerifying Post-Clean State...")
    post_audit = run_full_audit(df_clean)
    print(f"Initial rows: {len(df)}")
    print(f"Cleaned rows: {len(df_clean)}")
    print(f"Post-Clean Missing Values: {post_audit['Completeness']['total_missing']}")
    print(f"Post-Clean Accuracy Issues: {post_audit['Accuracy']['total_accuracy_issues']}")
    
    if post_audit['Completeness']['total_missing'] == 0 and post_audit['Accuracy']['total_accuracy_issues'] == 0:
        print("\nVerification Successful: Logic is solid.")
    else:
        print("\nVerification Failed: Issues remain.")

if __name__ == "__main__":
    test_modules()
