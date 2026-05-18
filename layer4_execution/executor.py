# layer4_execution/executor.py
import time
import logging
import pandas as pd
from sqlalchemy import text
from layer1_storage.db import readonly_engine
from layer4_execution.validator import validate_sql

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("executor")

def execute_query(sql: str) -> tuple[pd.DataFrame, dict]:
    """
    Returns (DataFrame, execution_meta).
    execution_meta = {query, rows, columns, exec_time_ms}
    """
    validate_sql(sql)

    t0 = time.perf_counter()
    try:
        with readonly_engine.connect() as conn:
            df = pd.read_sql(text(sql), conn)
    except Exception as e:
        raise RuntimeError(f"[DB ERROR] {e}\nQuery was:\n{sql}")
    elapsed_ms = (time.perf_counter() - t0) * 1000

    meta = {
        "query": sql,
        "rows": len(df),
        "columns": list(df.columns),
        "exec_time_ms": round(elapsed_ms, 2),
    }
    logger.info(f"Query executed | {meta['rows']} rows | {meta['exec_time_ms']}ms | cols={meta['columns']}")
    return df, meta