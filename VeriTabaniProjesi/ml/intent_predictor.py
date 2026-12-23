import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import accuracy_score, f1_score, roc_auc_score
import pickle
import os
import sys

# Add project root to sys.path
sys.path.append(os.getcwd())
from database.db_manager import DatabaseManager

class IntentPredictor:
    def __init__(self, model_path="ml/models/"):
        self.model_path = model_path
        self.db = DatabaseManager()
        self.le_visitor = LabelEncoder()
        self.le_month = LabelEncoder()
        self.scaler = StandardScaler()
        self.rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
        self.gb_model = GradientBoostingClassifier(n_estimators=100, random_state=42)
        
        if not os.path.exists(self.model_path):
            os.makedirs(self.model_path)

    def preprocess_data(self, df):
        df = df.copy()
        df['visitor_type'] = self.le_visitor.fit_transform(df['visitor_type'])
        df['month'] = self.le_month.fit_transform(df['month'])
        
        X = df.drop('revenue_generated', axis=1)
        y = df['revenue_generated']
        
        X_scaled = self.scaler.fit_transform(X)
        return X_scaled, y

    def train_and_evaluate(self):
        df = self.db.get_training_data()
        if df.empty:
            print("No data found for training. Seed the database first.")
            return
        
        X, y = self.preprocess_data(df)
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        
        print("Training Models...")
        self.rf_model.fit(X_train, y_train)
        self.gb_model.fit(X_train, y_train)
        
        # Evaluate RF
        rf_pred = self.rf_model.predict(X_test)
        rf_prob = self.rf_model.predict_proba(X_test)[:, 1]
        
        metrics = {
            "accuracy": accuracy_score(y_test, rf_pred),
            "f1": f1_score(y_test, rf_pred),
            "auc": roc_auc_score(y_test, rf_prob)
        }
        
        print(f"Random Forest Metrics: {metrics}")
        
        # Save models and transformers
        with open(os.path.join(self.model_path, "intent_model.pkl"), "wb") as f:
            pickle.dump({
                "rf": self.rf_model,
                "gb": self.gb_model,
                "le_visitor": self.le_visitor,
                "le_month": self.le_month,
                "scaler": self.scaler,
                "metrics": metrics
            }, f)
        
        return metrics

    def predict(self, input_data):
        """
        input_data: list of values in same order as training data
        """
        model_file = os.path.join(self.model_path, "intent_model.pkl")
        if not os.path.exists(model_file):
            self.train_and_evaluate()
            
        with open(model_file, "rb") as f:
            saved_data = pickle.load(f)
            
        rf = saved_data["rf"]
        le_v = saved_data["le_visitor"]
        le_m = saved_data["le_month"]
        scaler = saved_data["scaler"]
        
        # input_data is a dict
        df_input = pd.DataFrame([input_data])
        df_input['visitor_type'] = le_v.transform(df_input['visitor_type'])
        df_input['month'] = le_m.transform(df_input['month'])
        
        X_scaled = scaler.transform(df_input)
        
        prob = rf.predict_proba(X_scaled)[0][1]
        pred = rf.predict(X_scaled)[0]
        
        return pred, prob

if __name__ == "__main__":
    predictor = IntentPredictor()
    predictor.train_and_evaluate()
