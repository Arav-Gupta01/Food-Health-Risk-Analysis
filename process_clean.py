import pandas as pd

PATH = r"C:\foodrisk\raw_food.tsv"  # change if your file path differs
df = pd.read_csv(PATH, sep='\t', low_memory=False, nrows=10000)

# Column aliases to handle different headers
aliases = {
    "nutriscore_grade": ["nutriscore_grade", "nutrition_grade_fr"],
    "nova_group": ["nova_group", "nova_groups"],
    "countries_tags": ["countries_tags", "countries_tags_en", "countries"],
    "allergens": ["allergens", "allergens_en"],
    "product_name": ["product_name", "product_name_en", "product"],
    "brands": ["brands", "brands_tags"],
    "energy_100g": ["energy_100g", "energy-kcal_100g", "energy-kj_100g"],
    "proteins_100g": ["proteins_100g"],
    "fiber_100g": ["fiber_100g"],
    "sugars_100g": ["sugars_100g"],
    "salt_100g": ["salt_100g"],
    "additives_n": ["additives_n", "additives_n_en"],
    "last_modified_t": ["last_modified_t"],
}

def pick(col_opts, default=None):
    for c in col_opts:
        if c in df.columns:
            return df[c]
    return default

out = pd.DataFrame()
out["code"] = df.get("code")
out["product_name"]   = pick(aliases["product_name"])
out["brands"]         = pick(aliases["brands"])
out["countries_tags"] = pick(aliases["countries_tags"])
out["additives_n"]    = pd.to_numeric(pick(aliases["additives_n"], 0), errors="coerce")
out["sugars_100g"]    = pd.to_numeric(pick(aliases["sugars_100g"], 0), errors="coerce")
out["salt_100g"]      = pd.to_numeric(pick(aliases["salt_100g"], 0), errors="coerce")
out["energy_100g"]    = pd.to_numeric(pick(aliases["energy_100g"], 0), errors="coerce")
out["proteins_100g"]  = pd.to_numeric(pick(aliases["proteins_100g"], 0), errors="coerce")
out["fiber_100g"]     = pd.to_numeric(pick(aliases["fiber_100g"], 0), errors="coerce")
out["nutriscore_grade"]= pick(aliases["nutriscore_grade"])
out["nova_group"]     = pd.to_numeric(pick(aliases["nova_group"], 0), errors="coerce")
out["last_modified_t"]= pd.to_numeric(pick(aliases["last_modified_t"]), errors="coerce")
out["allergens"]      = pick(aliases["allergens"], "")

out = out.dropna(subset=["code"])

def get_country(x):
    if pd.isna(x) or x == "": return None
    s = str(x).split(",")[0]
    return s.split(":")[-1] if ":" in s else s
out["country"] = out["countries_tags"].apply(get_country)

def hri(r):
    s = 0
    if pd.notna(r["sugars_100g"]) and r["sugars_100g"] > 10: s += 2
    if pd.notna(r["salt_100g"])   and r["salt_100g"] > 1.5:  s += 2
    if pd.notna(r["additives_n"]) and r["additives_n"] >= 2: s += 1
    if isinstance(r["allergens"], str) and r["allergens"].strip() != "": s += 1
    return s
out["health_risk_index"] = out.apply(hri, axis=1)

ts = pd.to_datetime(out["last_modified_t"], unit="s", errors="coerce")
out["year"]  = ts.dt.strftime("%Y")
out["month"] = ts.dt.strftime("%m")

final_cols = ["code","product_name","brands","countries_tags","additives_n",
              "sugars_100g","salt_100g","energy_100g","proteins_100g","fiber_100g",
              "nutriscore_grade","nova_group","last_modified_t","allergens",
              "health_risk_index","country","year","month"]
out = out[final_cols].dropna(subset=["country"])

out.to_csv(r"C:\foodrisk\products_clean.csv", index=False)
print("Processed dataset saved:", len(out), "rows")
