"""Phase 4 skeleton: train a return-forecasting model and log to MLflow."""

from __future__ import annotations

import mlflow
import mlflow.sklearn
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split


def train_return_forecast(X, y, model_name="return-forecast-ridge"):
    """Train a ridge regression return forecaster and register in MLflow."""
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, shuffle=False
    )

    model = Ridge(alpha=1.0)
    model.fit(X_train, y_train)

    preds = model.predict(X_test)
    mse = mean_squared_error(y_test, preds)
    r2 = r2_score(y_test, preds)

    with mlflow.start_run(run_name="ridge-return-forecast"):
        mlflow.log_param("alpha", 1.0)
        mlflow.log_metric("mse", mse)
        mlflow.log_metric("r2", r2)
        mlflow.sklearn.log_model(model, "model", registered_model_name=model_name)

    print(f"Logged to MLflow: MSE={mse:.6f}, R2={r2:.6f}")
    return model