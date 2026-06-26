import pandas as pd
import numpy as np

def _sales_df():
    months = ["Jan","Feb","Mar","Apr","May","Jun",
              "Jul","Aug","Sep","Oct","Nov","Dec"]
    return pd.DataFrame({
        "Month": months ,
        "Revenue": [42000,38000,55000,61000,58000,72000,
                    68000,75000,80000,71000,83000,95000],
        "Expenses": [28000,25000,34000,38000,37000,45000,
                    43000,48000,50000,44000,52000,60000],
    })

def _temperature_df():
    months = ["Jan","Feb","Mar","Apr","May","Jun",
              "Jul","Aug","Sep","Oct","Nov","Dec"]
    return pd.DataFrame({
        "Month": months,
        "Kolkata": [18,21,28,34,38,36,31,30,29,26,22,19],
        "Mumbai": [24,26,28,30,32,29,27,27,28,28,26,24],
        "Dehli": [14,17,23,30,36,39,34,33,30,25,18,14],
    })

def _population_df():
    return pd.DataFrame({
        "Country": ["China","India","USA","Indonesia","Pakistan",
                       "Brazil","Nigeria","Bangladesh","Russia","Mexico"],
        "Population": [1412,1417,331,276,231,214,218,167,146,130],
        "Continent":  ["Asia","Asia","Americas","Asia","Asia",
                       "Americas","Africa","Asia","Europe","Americas"],
    })

def _scatter_df():
    np.random.seed(42)
    n = 80
    categories = np.random.choice(["Group A","Group B","Group C"], size=n)
    x = np.random.randn(n)*8 +20
    y= x*1.8 + np.random.randn(n)*8 + 20
    size = np.abs(np.random.randn(n))*10 + 5
    return pd.DataFrame({"X": np.round(x,2), "Y": np.round(y,2),
                         "Category": categories, "Size": np.round(size,1)})

def _stock_df():
    np.random.seed(7)
    days = pd.date_range("2024-01-01", periods=90, freq="B")
    price = 150 + np.cumsum(np.random.randn(90)*2)
    volume = np.abs(np.random.randn(90)*5_000_000 + 20_000_000)
    return pd.DataFrame({
        "Date":  days.strftime("%b %d"),
        "Price": np.round(price, 2),
        "Volume": np.round(volume).astype(int),
    })

def _iris_df():
    np.random.seed(0)
    n = 50
    species = (["setosa"]*n + ["versicolor"]*n + ["virginica"]*n)

    sl = np.concatenate([np.random.normal(5.0,.35,n),
                         np.random.normal(5.9,.52,n),
                         np.random.normal(6.6,.64,n)])
    
    sw = np.concatenate([np.random.normal(3.4,.38,n),
                         np.random.normal(2.77,.31,n),
                         np.random.normal(2.97,.32,n)])
    
    pl = np.concatenate([np.random.normal(1.46,.17,n),
                         np.random.normal(4.26,.47,n),
                         np.random.normal(5.55,.55,n)])
    
    return pd.DataFrame({
        "Species": species,
        "SepalLength": np.round(sl,1),
        "SepalWidth": np.round(sw,1),
        "PetalLength": np.round(pl,1),
    })

SAMPLE_DATASETS = {
    "Monthly Sales": {"df": _sales_df()},
    "Temperature":      {"df": _temperature_df()},
    "World Population": {"df": _population_df()},
    "Scatter Correlation": {"df": _scatter_df()},
    "Stock Prices":     {"df": _stock_df()},
    "Iris (Species)":   {"df": _iris_df()},
}

def compute_stats(series: pd.Series) -> dict:
    s = series.dropna()
    if s.empty:
        return {}
    return{
        "count": int(len(s)),
        "sum": float(s.sum()),
        "mean":   float(s.mean()),
        "median": float(s.median()),
        "min":    float(s.min()),
        "max":    float(s.max()),
        "std":    float(s.std()),
    }