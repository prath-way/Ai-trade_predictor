"""LSTM Deep Learning model for time-series stock prediction."""
import os
import numpy as np
import pandas as pd
from services.feature_engine import build_features, FEATURE_COLUMNS

# Suppress TF warnings
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'

LSTM_MODEL_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "saved_models")
os.makedirs(LSTM_MODEL_DIR, exist_ok=True)

LOOKBACK = 60  # 60-candle lookback window


def _build_lstm_model(n_features: int):
    """Build a Keras LSTM model."""
    try:
        from tensorflow.keras.models import Sequential
        from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
        from tensorflow.keras.optimizers import Adam
    except ImportError:
        return None

    model = Sequential([
        LSTM(128, return_sequences=True, input_shape=(LOOKBACK, n_features)),
        Dropout(0.3),
        BatchNormalization(),
        LSTM(64, return_sequences=True),
        Dropout(0.3),
        BatchNormalization(),
        LSTM(32, return_sequences=False),
        Dropout(0.2),
        Dense(16, activation='relu'),
        Dense(1, activation='sigmoid'),
    ])

    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss='binary_crossentropy',
        metrics=['accuracy'],
    )
    return model


def _create_sequences(X: np.ndarray, y: np.ndarray, lookback: int = LOOKBACK):
    """Create sequences for LSTM input."""
    Xs, ys = [], []
    for i in range(lookback, len(X)):
        Xs.append(X[i - lookback:i])
        ys.append(y[i])
    return np.array(Xs), np.array(ys)


def _normalize_features(X: np.ndarray):
    """Min-max normalize features per column."""
    mins = X.min(axis=0)
    maxs = X.max(axis=0)
    ranges = maxs - mins
    ranges[ranges == 0] = 1  # Avoid division by zero
    return (X - mins) / ranges, mins, maxs


class LSTMPredictor:
    """LSTM-based stock direction predictor."""

    def __init__(self):
        self.model = None
        self.is_trained = False
        self.metrics = {}
        self.feature_columns = FEATURE_COLUMNS
        self.mins = None
        self.maxs = None
        self.available = True

        # Check if TensorFlow is available
        try:
            import tensorflow
            self.available = True
        except ImportError:
            self.available = False
            print("⚠️ TensorFlow not available — LSTM model disabled")

    def train(self, df: pd.DataFrame, epochs: int = 50, batch_size: int = 32) -> dict:
        """Train the LSTM model."""
        if not self.available:
            return {"status": "unavailable", "reason": "TensorFlow not installed"}

        try:
            from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
        except ImportError:
            return {"status": "unavailable", "reason": "TensorFlow not installed"}

        # Build features
        df = build_features(df)
        df = df.dropna(subset=self.feature_columns + ["target"])

        if len(df) < LOOKBACK + 50:
            return {"status": "error", "reason": "Not enough data for LSTM training"}

        X_raw = df[self.feature_columns].values
        y_raw = df["target"].values

        # Normalize
        X_norm, self.mins, self.maxs = _normalize_features(X_raw)

        # Create sequences
        X_seq, y_seq = _create_sequences(X_norm, y_raw, LOOKBACK)

        # Time-series split (80/20, no shuffle)
        split = int(len(X_seq) * 0.8)
        X_train, X_test = X_seq[:split], X_seq[split:]
        y_train, y_test = y_seq[:split], y_seq[split:]

        # Build model
        n_features = X_train.shape[2]
        self.model = _build_lstm_model(n_features)

        if self.model is None:
            return {"status": "unavailable", "reason": "Failed to build LSTM model"}

        # Callbacks
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=1e-6),
        ]

        # Train
        history = self.model.fit(
            X_train, y_train,
            validation_data=(X_test, y_test),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=0,
        )

        # Evaluate
        y_pred_prob = self.model.predict(X_test, verbose=0).flatten()
        y_pred = (y_pred_prob > 0.5).astype(int)

        accuracy = float(np.mean(y_pred == y_test) * 100)
        val_loss = float(min(history.history.get('val_loss', [999])))

        self.is_trained = True
        self.metrics = {
            "accuracy": round(accuracy, 2),
            "val_loss": round(val_loss, 4),
            "epochs_trained": len(history.history['loss']),
            "train_samples": len(X_train),
            "test_samples": len(X_test),
        }

        return self.metrics

    def predict(self, df: pd.DataFrame) -> float:
        """Predict probability of price going UP for the latest data point."""
        if not self.available or not self.is_trained or self.model is None:
            return 50.0  # Neutral fallback

        # Build features
        df = build_features(df)
        df = df.dropna(subset=self.feature_columns)

        if len(df) < LOOKBACK:
            return 50.0

        X_raw = df[self.feature_columns].values

        # Normalize using training stats
        ranges = self.maxs - self.mins
        ranges[ranges == 0] = 1
        X_norm = (X_raw - self.mins) / ranges

        # Take last LOOKBACK rows
        X_latest = X_norm[-LOOKBACK:].reshape(1, LOOKBACK, len(self.feature_columns))

        # Predict
        prob = float(self.model.predict(X_latest, verbose=0)[0][0])
        return round(prob * 100, 2)

    def save(self, symbol: str):
        """Save model to disk."""
        if self.model and self.is_trained:
            path = os.path.join(LSTM_MODEL_DIR, f"{symbol.upper()}_lstm.keras")
            self.model.save(path)
            # Save normalization params
            np.savez(
                os.path.join(LSTM_MODEL_DIR, f"{symbol.upper()}_lstm_norm.npz"),
                mins=self.mins, maxs=self.maxs
            )

    def load(self, symbol: str) -> bool:
        """Load model from disk."""
        if not self.available:
            return False
        try:
            from tensorflow.keras.models import load_model
            path = os.path.join(LSTM_MODEL_DIR, f"{symbol.upper()}_lstm.keras")
            norm_path = os.path.join(LSTM_MODEL_DIR, f"{symbol.upper()}_lstm_norm.npz")
            if os.path.exists(path) and os.path.exists(norm_path):
                self.model = load_model(path)
                norm_data = np.load(norm_path)
                self.mins = norm_data['mins']
                self.maxs = norm_data['maxs']
                self.is_trained = True
                return True
        except Exception:
            pass
        return False


# Singleton
lstm_predictor = LSTMPredictor()
