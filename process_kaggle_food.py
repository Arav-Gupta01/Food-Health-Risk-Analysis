import pandas as pd

# Step 1: load the TSV file (tab-separated)
df = pd.read_csv(r"C:\foodrisk\raw_food.tsv", sep='\t', low_memory=False).head(10000)

# Step 2: keep only the columns we need
cols = [
    'code','product_name','brands','countries_tags','additives_n',
    'sugars_100g','salt_100g','energy_100g','proteins_100g','fiber_100g',
    'nutriscore_grade','nova_group','last_modified_t','allergens'
]
df = df[cols]

# Step 3: convert numbers and handle missing data
df = df.dropna(subset=['code'])
for col in ['additives_n','sugars_100g','salt_100g','nova_group']:
    df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)

# Step 4: extract country name
def get_country(x):
    if pd.isna(x): return None
    x = str(x)
    if ',' in x: x = x.split(',')[0]
    if ':' in x: x = x.split(':')[-1]
    return x
df['country'] = df['countries_tags'].apply(get_country)

# Step 5: calculate Health Risk Index (0–6)
def hri(row):
    s = 0
    if row['sugars_100g'] > 10: s += 2
    if row['salt_100g'] > 1.5:  s += 2
    if row['additives_n'] >= 2: s += 1
    if isinstance(row['allergens'], str) and row['allergens'].strip() != '': s += 1
    return s
df['health_risk_index'] = df.apply(hri, axis=1)

# Step 6: add year and month (from last_modified_t)
df['year']  = pd.to_datetime(df['last_modified_t'], unit='s', errors='coerce').dt.strftime('%Y')
df['month'] = pd.to_datetime(df['last_modified_t'], unit='s', errors='coerce').dt.strftime('%m')

# Step 7: drop empty countries and save new CSV
df = df.dropna(subset=['country'])
df.to_csv(r"C:\foodrisk\products_clean.csv", index=False)
print("Processed dataset saved with", len(df), "rows")
