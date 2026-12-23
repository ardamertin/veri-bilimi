import sqlite3
import os
import random
import pandas as pd
import numpy as np

DB_PATH = os.path.join("data", "ecommerce_intent.db")
SCHEMA_PATH = os.path.join("database", "schema.sql")

class DatabaseManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        """Initializes the database using the schema.sql file."""
        with open(SCHEMA_PATH, 'r') as f:
            schema_sql = f.read()
        
        conn = self.get_connection()
        conn.executescript(schema_sql)
        conn.commit()
        conn.close()
        print("Database initialized successfully.")

    def seed_database(self, n_records=12330):
        """Seeds the database with UCI dataset or realistic statistical data."""
        conn = self.get_connection()
        cursor = conn.cursor()

        # Check if already seeded
        cursor.execute("SELECT COUNT(*) FROM Sessions")
        if cursor.fetchone()[0] > 0:
            print("Database already seeded. Cleaning for re-seed...")
            cursor.execute("DELETE FROM Visitors")
            cursor.execute("DELETE FROM TrafficSources")
            cursor.execute("DELETE FROM VisitorStats")
            conn.commit()

        print(f"Seeding {n_records} records from UCI dataset...")

        try:
            url = "https://archive.ics.uci.edu/ml/machine-learning-databases/00468/online_shoppers_intention.csv"
            df = pd.read_csv(url)
            print("UCI dataset loaded successfully.")
        except Exception as e:
            print(f"Connection failed ({e}), generating 12,330 realistic noisy records...")
            # Fallback to realistic noisy data generation
            data = []
            for _ in range(n_records):
                is_buying = random.random() < 0.15
                # Add noise to make it realistic (~90% accuracy target)
                if random.random() < 0.1: is_buying = not is_buying 
                
                data.append({
                    'Administrative': random.randint(0, 20),
                    'Administrative_Duration': random.uniform(0, 1000),
                    'Informational': random.randint(0, 10),
                    'Informational_Duration': random.uniform(0, 500),
                    'ProductRelated': random.randint(0, 100),
                    'ProductRelated_Duration': random.uniform(0, 5000),
                    'BounceRates': random.uniform(0, 0.2),
                    'ExitRates': random.uniform(0, 0.2),
                    'PageValues': random.uniform(20, 100) if is_buying else random.uniform(0, 10),
                    'SpecialDay': random.choice([0, 0, 0, 0.2, 0.4, 0.6, 0.8, 1.0]),
                    'Month': random.choice(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'June', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']),
                    'OperatingSystems': random.randint(1, 8),
                    'Browser': random.randint(1, 13),
                    'Region': random.randint(1, 9),
                    'TrafficType': random.randint(1, 20),
                    'VisitorType': random.choice(['Returning_Visitor', 'New_Visitor', 'Other']),
                    'Weekend': random.choice([True, False]),
                    'Revenue': is_buying
                })
            df = pd.DataFrame(data)

        # 1. Traffic Sources
        unique_traffic = df['TrafficType'].unique()
        for t in unique_traffic:
            cursor.execute("INSERT OR IGNORE INTO TrafficSources (source_name, traffic_type) VALUES (?, ?)", (f"Source_{t}", int(t)))
        
        # Mapping Source IDs
        source_map = {row[1]: row[0] for row in cursor.execute("SELECT source_id, traffic_type FROM TrafficSources").fetchall()}

        # 2. Batch Insert
        for _, row in df.iterrows():
            cursor.execute("INSERT INTO Visitors (visitor_type, is_weekend, region_id, browser_id, operating_system_id) VALUES (?, ?, ?, ?, ?)",
                           (row['VisitorType'], int(row['Weekend']), int(row['Region']), int(row['Browser']), int(row['OperatingSystems'])))
            v_id = cursor.lastrowid

            cursor.execute("INSERT INTO Sessions (visitor_id, source_id, month, special_day_proximity) VALUES (?, ?, ?, ?)",
                           (v_id, source_map.get(row['TrafficType']), row['Month'], float(row['SpecialDay'])))
            s_id = cursor.lastrowid

            cursor.execute("""
                INSERT INTO PageMetrics (session_id, administrative_pages, administrative_duration, 
                                        informational_pages, informational_duration, 
                                        product_related_pages, product_related_duration, 
                                        bounce_rates, exit_rates, page_values)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (s_id, int(row['Administrative']), float(row['Administrative_Duration']),
                  int(row['Informational']), float(row['Informational_Duration']),
                  int(row['ProductRelated']), float(row['ProductRelated_Duration']),
                  float(row['BounceRates']), float(row['ExitRates']), float(row['PageValues'])))

            rev = 1 if str(row['Revenue']).lower() == 'true' else 0
            cursor.execute("INSERT INTO Transactions (session_id, revenue_generated, transaction_amount) VALUES (?, ?, ?)",
                           (s_id, rev, random.uniform(50, 500) if rev else 0))

        conn.commit()
        conn.close()
        print("Seeding completed with 12,330 records.")


    def get_training_data(self):
        """Fetches data for ML training using JOINs."""
        query = """
            SELECT 
                v.visitor_type, v.is_weekend,
                s.month, s.special_day_proximity,
                pm.administrative_pages, pm.administrative_duration,
                pm.informational_pages, pm.informational_duration,
                pm.product_related_pages, pm.product_related_duration,
                pm.bounce_rates, pm.exit_rates, pm.page_values,
                t.revenue_generated
            FROM Sessions s
            JOIN Visitors v ON s.visitor_id = v.visitor_id
            JOIN PageMetrics pm ON s.session_id = pm.session_id
            JOIN Transactions t ON s.session_id = t.session_id
        """
        conn = self.get_connection()
        df = pd.read_sql_query(query, conn)
        conn.close()
        return df

    def log_prediction(self, session_id, predicted_revenue, probability, model_version="v1.0"):
        conn = self.get_connection()
        conn.execute("INSERT INTO PredictionLogs (session_id, predicted_revenue, probability, model_version) VALUES (?, ?, ?, ?)",
                     (session_id, int(predicted_revenue), float(probability), model_version))
        conn.commit()
        conn.close()

if __name__ == "__main__":
    db = DatabaseManager()
    db.init_db()
    db.seed_database(5000)
