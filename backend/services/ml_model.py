"""ML model training — walk-forward validation, LSTM ensemble, improved accuracy."""
import os
import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from services.feature_engine import build_features, FEATURE_COLUMNS

MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "saved_models")
os.makedirs(MODEL_DIR, exist_ok=True)


class StockPredictor:
    """Enhanced ensemble stock direction predictor with walk-forward validation."""

    def __init__(self):
        self.models = {
            "logistic_regression": LogisticRegression(max_iter=2000, C=0.5, random_state=42),
            "random_forest": RandomForestClassifier(
                n_estimators=300, max_depth=12, min_samples_split=10,
                min_samples_leaf=5, random_state=42
            ),
            "xgboost": XGBClassifier(
                n_estimators=300, max_depth=8, learning_rate=0.05,
                subsample=0.8, colsample_bytree=0.8,
                use_label_encoder=False, eval_metric="logloss",
                reg_alpha=0.1, reg_lambda=1.0,
                random_state=42,
            ),
            "gradient_boosting": GradientBoostingClassifier(
                n_estimators=200, max_depth=6, learning_rate=0.05,
                subsample=0.8, random_state=42,
            ),
        }
        self.scaler = StandardScaler()
        self.is_trained = False
        self.metrics = {}
        self.feature_columns = FEATURE_COLUMNS
        self.walk_forward_results = []

        # LSTM predictor (lazy load)
        self._lstm = None
        self._lstm_available = None

    @property
    def lstm(self):
        """Lazy load LSTM predictor."""
        if self._lstm is None:
            try:
                from services.lstm_model import lstm_predictor
                self._lstm = lstm_predictor
                self._lstm_available = lstm_predictor.available
            except ImportError:
                self._lstm_available = False
        return self._lstm

    def prepare_data(self, df: pd.DataFrame):
        """Build features and return clean X, y."""
        df = build_features(df)
        df = df.dropna(subset=self.feature_columns + ["target"])

        X = df[self.feature_columns].values
        y = df["target"].values

        # Replace any remaining nan/inf with 0
        X = np.nan_to_num(X, nan=0.0, posinf=0.0, neginf=0.0)

        return X, y, df

    def train(self, df: pd.DataFrame) -> dict:
        """Train all models using walk-forward validation for robust accuracy estimation."""
        X, y, full_df = self.prepare_data(df)

        if len(X) < 100:
            return {"error": "Not enough data (need 100+ rows)"}

        # Scale features
        X_scaled = self.scaler.fit_transform(X)

        # ── Walk-Forward Validation ──────────────────────
        # Rolling window: train on 80%, test on next 10%, step forward
        n = len(X_scaled)
        window_size = int(n * 0.6)
        step_size = int(n * 0.1)
        wf_results = []

        for start in range(0, n - window_size - step_size, step_size):
            train_end = start + window_size
            test_end = min(train_end + step_size, n)

            X_train_wf = X_scaled[start:train_end]
            y_train_wf = y[start:train_end]
            X_test_wf = X_scaled[train_end:test_end]
            y_test_wf = y[train_end:test_end]

            if len(X_test_wf) < 5:
                continue

            # Quick train on XGBoost for walk-forward
            wf_model = XGBClassifier(
                n_estimators=100, max_depth=6, learning_rate=0.1,
                use_label_encoder=False, eval_metric="logloss",
                verbosity=0, random_state=42,
            )
            wf_model.fit(X_train_wf, y_train_wf)
            wf_acc = accuracy_score(y_test_wf, wf_model.predict(X_test_wf))
            wf_results.append(wf_acc)

        self.walk_forward_results = wf_results

        # ── Final Training (on all data except last 20%) ─
        split = int(len(X_scaled) * 0.8)
        X_train, X_test = X_scaled[:split], X_scaled[split:]
        y_train, y_test = y[:split], y[split:]

        results = {}
        for name, model in self.models.items():
            model.fit(X_train, y_train)
            y_pred = model.predict(X_test)
            accuracy = accuracy_score(y_test, y_pred)

            # Cross-validation
            cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring="accuracy")

            results[name] = {
                "accuracy": round(accuracy * 100, 2),
                "cv_mean": round(cv_scores.mean() * 100, 2),
                "cv_std": round(cv_scores.std() * 100, 2),
            }

        # ── LSTM Training ────────────────────────────────
        if self.lstm and self._lstm_available:
            try:
                lstm_metrics = self.lstm.train(df, epochs=50, batch_size=32)
                results["lstm"] = lstm_metrics
            except Exception as e:
                results["lstm"] = {"status": "failed", "error": str(e)}

        # Walk-forward summary
        if wf_results:
            results["walk_forward"] = {
                "mean_accuracy": round(np.mean(wf_results) * 100, 2),
                "std_accuracy": round(np.std(wf_results) * 100, 2),
                "windows_tested": len(wf_results),
                "min_accuracy": round(np.min(wf_results) * 100, 2),
                "max_accuracy": round(np.max(wf_results) * 100, 2),
            }

        self.is_trained = True
        self.metrics = results
        return results

    def predict(self, df: pd.DataFrame) -> dict:
        """Get ensemble prediction including LSTM."""
        if not self.is_trained:
            raise ValueError("Models not trained yet. Call train() first.")

        X, _, full_df = self.prepare_data(df)

        if len(X) == 0:
            raise ValueError("Not enough data for prediction.")

        # Scale
        X_scaled = self.scaler.transform(X)
        latest = X_scaled[-1:].reshape(1, -1)

        # ── Classic model predictions ────────────────────
        probabilities = {}
        for name, model in self.models.items():
            prob = model.predict_proba(latest)[0]
            probabilities[name] = round(float(prob[1]) * 100, 2)

        # ── LSTM prediction ──────────────────────────────
        lstm_prob = 50.0
        if self.lstm and self._lstm_available and self.lstm.is_trained:
            try:
                lstm_prob = self.lstm.predict(df)
                probabilities["lstm"] = round(lstm_prob, 2)
            except Exception:
                lstm_prob = 50.0

        # ── Ensemble (weighted) ──────────────────────────
        # Weights: LSTM 25%, XGBoost 30%, GBM 20%, RF 15%, LR 10%
        weights = {
            "logistic_regression": 0.10,
            "random_forest": 0.15,
            "xgboost": 0.30,
            "gradient_boosting": 0.20,
        }

        # Add LSTM weight if available
        if "lstm" in probabilities:
            weights["lstm"] = 0.25
            # Re-normalize other weights
            total_other = sum(v for k, v in weights.items() if k != "lstm")
            for k in weights:
                if k != "lstm":
                    weights[k] *= 0.75 / total_other
        else:
            # Without LSTM, normalize to 1.0
            total = sum(weights.values())
            weights = {k: v / total for k, v in weights.items()}

        ensemble_prob = sum(
            probabilities.get(k, 50.0) * w
            for k, w in weights.items()
        )
        ensemble_prob = round(ensemble_prob, 2)

        # ── Confidence assessment ────────────────────────
        # Agreement: if models agree, confidence is higher
        model_probs = list(probabilities.values())
        agreement = 1 - (np.std(model_probs) / 50)  # 0 = disagree, 1 = agree
        agreement = max(0, min(1, agreement))

        direction = "UP" if ensemble_prob > 50 else "DOWN"

        # Walk-forward adjusted confidence
        wf_reliable = True
        if self.walk_forward_results:
            wf_mean = np.mean(self.walk_forward_results) * 100
            if wf_mean < 52:  # Model not better than random
                wf_reliable = False

        if ensemble_prob >= 70 and agreement > 0.6 and wf_reliable:
            confidence = "HIGH"
        elif ensemble_prob >= 55 and agreement > 0.4:
            confidence = "MEDIUM"
        else:
            confidence = "LOW"

        # Feature values for signal engine
        features_df = full_df.iloc[-1]

        return {
            "probability": ensemble_prob,
            "direction": direction,
            "confidence": confidence,
            "model_agreement": round(agreement * 100, 2),
            "model_scores": probabilities,
            "walk_forward_reliable": wf_reliable,
            "latest_features": {
                "rsi": float(features_df.get("rsi", 50)),
                "atr": float(features_df.get("atr", 0)),
                "sma_20": float(features_df.get("sma_20", 0)),
                "sma_50": float(features_df.get("sma_50", 0)),
                "macd": float(features_df.get("macd", 0)),
                "close": float(features_df.get("close", 0)),
                "adx": float(features_df.get("adx", 0)),
                "bb_pct_b": float(features_df.get("bb_pct_b", 0.5)),
                "stoch_k": float(features_df.get("stoch_k", 50)),
                "volume_ratio": float(features_df.get("volume_ratio", 1)),
            }
        }

    def save(self, symbol: str):
        """Save trained models to disk."""
        for name, model in self.models.items():
            path = os.path.join(MODEL_DIR, f"{symbol.upper()}_{name}.pkl")
            joblib.dump(model, path)
        # Save scaler
        joblib.dump(self.scaler, os.path.join(MODEL_DIR, f"{symbol.upper()}_scaler.pkl"))
        # Save LSTM
        if self.lstm and self.lstm.is_trained:
            self.lstm.save(symbol)

    def load(self, symbol: str) -> bool:
        """Load trained models from disk."""
        all_loaded = True
        for name in self.models:
            path = os.path.join(MODEL_DIR, f"{symbol.upper()}_{name}.pkl")
            if os.path.exists(path):
                self.models[name] = joblib.load(path)
            else:
                all_loaded = False

        scaler_path = os.path.join(MODEL_DIR, f"{symbol.upper()}_scaler.pkl")
        if os.path.exists(scaler_path):
            self.scaler = joblib.load(scaler_path)
        else:
            all_loaded = False

        self.is_trained = all_loaded

        # Try loading LSTM
        if self.lstm:
            self.lstm.load(symbol)

        return all_loaded


# Singleton
predictor = StockPredictor()
