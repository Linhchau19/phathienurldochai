import pandas as pd
import numpy as np
import joblib
import os
import re
import logging
from urllib.parse import urlparse
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import math
from collections import Counter

logger = logging.getLogger(__name__)

class URLDetector:
    def __init__(self, model_dir="models"):
        self.model_dir = model_dir
        if not os.path.exists(self.model_dir):
            os.makedirs(self.model_dir)
            
        self.models = {
            "Random Forest": None,
            "Naive Bayes": None,
            "SVM": None
        }
        self.feature_names = [
            'length', 'dot_count', 'slash_count', 'hyphen_count', 
            'at_count', 'question_count', 'equal_count', 'is_https', 
            'digit_count', 'special_char_count', 'has_ip',
            'domain_entropy', 'domain_length'
        ]
        self.metrics = {}

    def validate_url(self, url):
        cleaned_url = str(url).strip()
        if not cleaned_url:
            raise ValueError("URL cannot be empty.")

        parsed = urlparse(cleaned_url)
        if parsed.scheme.lower() not in {"http", "https"}:
            raise ValueError("URL must start with http:// or https://")
        if not parsed.netloc:
            raise ValueError("URL missing valid domain.")

        return cleaned_url

    def _calculate_entropy(self, text):
        if not text:
            return 0
        entropy = 0
        for count in Counter(text).values():
            p_x = float(count) / len(text)
            entropy -= p_x * math.log(p_x, 2)
        return entropy

    def extract_features(self, url):
        url = str(url).lower()
        parsed = urlparse(url if "://" in url else "http://" + url)
        domain = parsed.netloc
        
        has_ip = 1 if re.search(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', url) else 0
        
        special_chars = r'[!@#$%^&*(),.?":{}|<>]'
        special_char_count = len(re.findall(special_chars, url))
        
        features = [
            len(url),
            url.count('.'),
            url.count('/'),
            url.count('-'),
            url.count('@'),
            url.count('?'),
            url.count('='),
            1 if url.startswith("https") else 0,
            sum(c.isdigit() for c in url),
            special_char_count,
            has_ip,
            self._calculate_entropy(domain),
            len(domain)
        ]
        return features

    def train(self, csv_path):
        if not os.path.exists(csv_path):
            return False, "File not found"

        data = pd.read_csv(csv_path)
        data = data.drop_duplicates(subset=['url'])
        
        X = np.array([self.extract_features(u) for u in data["url"]])
        y = data["label"]

        stratify_labels = y if y.nunique() > 1 else None
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=stratify_labels
        )

        # 1. RANDOM FOREST
        rf = RandomForestClassifier(n_estimators=100, random_state=42)
        rf.fit(X_train, y_train)
        self.models["Random Forest"] = rf
        
        # 2. NAIVE BAYES
        nb = GaussianNB()
        nb.fit(X_train, y_train)
        self.models["Naive Bayes"] = nb

        # 3. SVM
        svm = SVC(probability=True, random_state=42)
        svm.fit(X_train, y_train)
        self.models["SVM"] = svm

        results = []
        for name, model in self.models.items():
            pred = model.predict(X_test)
            metrics = {
                "Model": name,
                "Accuracy": accuracy_score(y_test, pred),
                "Precision": precision_score(y_test, pred, zero_division=0),
                "Recall": recall_score(y_test, pred, zero_division=0),
                "F1": f1_score(y_test, pred, zero_division=0)
            }
            results.append(metrics)
            joblib.dump(model, os.path.join(self.model_dir, f"{name.lower().replace(' ', '_')}.pkl"))
        
        self.metrics = pd.DataFrame(results)
        self.metrics.to_csv(os.path.join(self.model_dir, "metrics.csv"), index=False)
        return True, self.metrics

    def load_models(self):
        try:
            loaded_any = False
            for name in self.models.keys():
                path = os.path.join(self.model_dir, f"{name.lower().replace(' ', '_')}.pkl")
                if os.path.exists(path):
                    self.models[name] = joblib.load(path)
                    loaded_any = True
            
            metrics_path = os.path.join(self.model_dir, "metrics.csv")
            if os.path.exists(metrics_path):
                self.metrics = pd.read_csv(metrics_path)
            return loaded_any
        except Exception:
            logger.exception("Failed to load models")
            return False

    def predict(self, url, model_name="Random Forest"):
        model = self.models.get(model_name)
        if model is None:
            if not self.load_models() or self.models.get(model_name) is None:
                return None, None
        
        cleaned_url = self.validate_url(url)
        model = self.models[model_name]
        features = np.array([self.extract_features(cleaned_url)])
        prediction = model.predict(features)[0]
        probability = model.predict_proba(features)[0]
        return prediction, probability

    def get_feature_importance(self):
        if self.models["Random Forest"] is not None:
            importances = self.models["Random Forest"].feature_importances_
            feature_imp = pd.DataFrame({
                'Feature': self.feature_names,
                'Importance': importances
            }).sort_values(by='Importance', ascending=False)
            return feature_imp
        return None

    def get_system_stats(self, csv_path="url_data.csv"):
        stats = {
            "Models Loaded": sum(1 for m in self.models.values() if m is not None),
            "Dataset Size": 0,
            "Healthy": False
        }
        if os.path.exists(csv_path):
            try:
                df = pd.read_csv(csv_path)
                stats["Dataset Size"] = len(df)
            except Exception:
                pass
            
        if stats["Models Loaded"] > 0:
            stats["Healthy"] = True
        return stats
