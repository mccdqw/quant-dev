"""Example Airflow DAG: daily market data ingestion + signal refresh.

Phase 3 skeleton. Swap in Polygon / Alpaca / Yahoo Finance as the data source.
"""

from __future__ import annotations

import logging
from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

logger = logging.getLogger(__name__)

default_args = {
    "owner": "quant-dev",
    "depends_on_past": False,
    "email_on_failure": False,
    "email_on_retry": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=5),
}

with DAG(
    dag_id="daily_market_data_ingestion",
    default_args=default_args,
    description="Ingest daily market data and refresh signals",
    schedule_interval="0 6 * * *",  # 06:00 UTC daily
    start_date=datetime(2024, 1, 1),
    catchup=False,
    tags=["quant", "data-pipeline"],
) as dag:

    def fetch_prices(**context):
        """Placeholder: fetch daily prices for equities/futures."""
        logger.info("Fetching daily prices...")
        # Example: prices = data_provider.fetch_daily(tickers=["AAPL", "MSFT", "SPY"])
        return {"status": "prices_fetched"}

    def compute_signals(**context):
        """Placeholder: compute alpha signals from prices."""
        logger.info("Computing alpha signals...")
        return {"status": "signals_computed"}

    def store_to_timescaledb(**context):
        """Placeholder: write prices + signals to TimescaleDB."""
        logger.info("Storing to TimescaleDB...")
        return {"status": "stored"}

    def alert_on_completion(**context):
        """Placeholder: Slack / email alert."""
        logger.info("Pipeline complete.")

    fetch_task = PythonOperator(
        task_id="fetch_prices",
        python_callable=fetch_prices,
    )

    signals_task = PythonOperator(
        task_id="compute_signals",
        python_callable=compute_signals,
    )

    store_task = PythonOperator(
        task_id="store_to_timescaledb",
        python_callable=store_to_timescaledb,
    )

    alert_task = PythonOperator(
        task_id="alert_on_completion",
        python_callable=alert_on_completion,
    )

    fetch_task >> signals_task >> store_task >> alert_task