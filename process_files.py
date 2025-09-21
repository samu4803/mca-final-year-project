import pandas as pd
import os
import re

# --- Configuration ---
# You can change these folder names if you like.
SOURCE_FOLDER = 'excel'
CSV_FOLDER = 'csv'
MERGED_FOLDER = 'merged'
MERGED_FILENAME = 'final_merged_report.csv'

def clean_and_process_dataframe(df, filename):
    """
    Applies all the cleaning and transformation rules to a single DataFrame.
    """
    # 1. Remove rows that have data in only one cell (often from merged cells).
    # We keep rows that have at least 2 non-empty cells.
    df.dropna(thresh=2, inplace=True)

    # 2. Extract Year and Month from the filename.
    # Extracts the first 4-digit number as the year.
    year_match = re.search(r'\b(\d{4})\b', filename)
    year = year_match.group(1) if year_match else 'Unknown_Year'
    
    # Extracts the full name of a month.
    months_pattern = r'\b(January|February|March|April|May|June|July|August|September|October|November|December)\b'
    month_match = re.search(months_pattern, filename, re.IGNORECASE)
    month = month_match.group(1).capitalize() if month_match else 'Unknown_Month'
    
    # 3. Insert 'Year' and 'Month' columns at the beginning.
    df.insert(0, 'Year', year)
    df.insert(1, 'Month', month)

    # 4. Clean the data in every cell of the DataFrame.
    for col in df.columns:
        # Convert column to string type to apply string operations reliably.
        df[col] = df[col].astype(str)
        # Remove any text within parentheses, e.g., "Value (extra info)" -> "Value".
        df[col] = df[col].str.replace(r'\s*\([^)]*\)', '', regex=True)
        # Replace newline characters with a space.
        df[col] = df[col].str.replace('\n', ' ', regex=False)
        # Trim leading and trailing whitespace from every cell.
        df[col] = df[col].str.strip()

    # 5. Concatenate the first *original* data column with its header.
    # After adding 'Year' and 'Month', this column is now at the 3rd position (index 2).
    if len(df.columns) > 2:
        first_data_col_name = df.columns[2]
        df[first_data_col_name] = first_data_col_name + ' ' + df[first_data_col_name]
        # Trim whitespace again after concatenation.
        df[first_data_col_name] = df[first_data_col_name].str.strip()
        
    return df

def main():
    """
    Main function to execute the script.
    """
    # Create the output directories if they don't already exist.
    os.makedirs(CSV_FOLDER, exist_ok=True)
    os.makedirs(MERGED_FOLDER, exist_ok=True)
    
    print(f"📁 Reading files from: '{SOURCE_FOLDER}'...")

    # Find all Excel files (.xlsx or .xls) in the source folder.
    try:
        all_files = os.listdir(SOURCE_FOLDER)
    except FileNotFoundError:
        print(f"\n❌ ERROR: The source folder '{SOURCE_FOLDER}' was not found.")
        print("Please create it and add your Excel files before running the script.")
        return
        
    excel_files = [f for f in all_files if f.endswith(('.xlsx', '.xls')) and not f.startswith('~')]
    
    if not excel_files:
        print(f"\n⚠️ No Excel files found in '{SOURCE_FOLDER}'. Exiting.")
        return

    all_dataframes = []

    # Process each Excel file one by one.
    for filename in excel_files:
        file_path = os.path.join(SOURCE_FOLDER, filename)
        print(f"\nProcessing '{filename}'...")
        
        try:
            # Read the Excel file into a pandas DataFrame.
            df = pd.read_excel(file_path, engine='openpyxl')
            
            # Apply all the transformation logic.
            cleaned_df = clean_and_process_dataframe(df, filename)
            
            # Save the cleaned data to a new .csv file.
            csv_filename = os.path.splitext(filename)[0] + '.csv'
            csv_path = os.path.join(CSV_FOLDER, csv_filename)
            cleaned_df.to_csv(csv_path, index=False)
            print(f"  -> ✅ Saved intermediate CSV to '{csv_path}'")
            
            # Add the processed DataFrame to our list for the final merge.
            all_dataframes.append(cleaned_df)
            
        except Exception as e:
            print(f"  -> ❌ Error processing {filename}: {e}")

    # Merge all the processed data into a single file.
    if all_dataframes:
        print("\nMerging all processed files...")
        final_df = pd.concat(all_dataframes, ignore_index=True)
        
        final_output_path = os.path.join(MERGED_FOLDER, MERGED_FILENAME)
        final_df.to_csv(final_output_path, index=False)
        
        print(f"\n✨ Success! All files have been processed and merged.")
        print(f"Final output saved to: '{final_output_path}'")
    else:
        print("\nNo files were processed successfully. No merged file was created.")

if __name__ == "__main__":
    main()