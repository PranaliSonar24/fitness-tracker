import pandas as pd

def get_analysis(conn):
    df = pd.read_sql("SELECT * FROM fitness_data", conn)

    total_steps = df["steps"].sum()
    avg_calories = df["calories"].mean()
    max_steps = df["steps"].max()

    return total_steps, avg_calories, max_steps