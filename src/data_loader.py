import pandas as pd

class AnimeDataLoader:
    def __init__(self, in_csv, out_csv):
        self.in_csv = in_csv
        self.out_csv = out_csv
    
    def load_and_process_data(self):
        # Load the data from the input CSV file
        df = pd.read_csv(self.in_csv, encoding='utf-8', on_bad_lines='skip')

        df.columns = [col.strip() for col in df.columns]

        normalized_columns = {col.lower(): col for col in df.columns}
        aliases = {
            'Name': ['name', 'title'],
            'Genre': ['genre', 'genres'],
            'Synopsis': ['synopsis', 'sypnopsis', 'overview', 'description']
        }

        rename_map = {}
        for target, candidates in aliases.items():
            if target in df.columns:
                continue
            for candidate in candidates:
                source_col = normalized_columns.get(candidate)
                if source_col:
                    rename_map[source_col] = target
                    break
        if rename_map:
            df = df.rename(columns=rename_map)
        
        # Process the data (e.g., handle missing values, convert data types)
        required_cols = {'Name', 'Genre', 'Synopsis'}
        missing = required_cols - set(df.columns)
        if missing:
            raise ValueError(f"Missing required columns: {missing}. Available columns: {list(df.columns)}")
        
        df = df.dropna(subset=['Name', 'Genre', 'Synopsis'])
        df['Name'] = df['Name'].astype(str).str.strip()
        df['Genre'] = df['Genre'].astype(str).str.strip()
        df['Synopsis'] = df['Synopsis'].astype(str).str.strip()
        
        df['combined_info'] = ("Title: " + df['Name'] + ' Genre: ' + df['Genre'] + ' Overview: ' + df['Synopsis'])
        # Save the processed data to the output CSV file
        df[['combined_info']].to_csv(self.out_csv, index=False, encoding='utf-8')
        return self.out_csv