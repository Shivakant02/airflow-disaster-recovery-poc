"""
Disaster Recovery DAG 3 - Test DAG with Intentional Failure
This DAG runs hourly and contains 4 tasks where the 2nd task fails
"""
from datetime import datetime, timedelta
import time
import random
from airflow import DAG
from airflow.operators.python import PythonOperator

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2025, 11, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 0,
    'retry_delay': timedelta(seconds=30)
}

def start_task():
    """Starting task"""
    print("Starting disaster recovery DAG 3")
    print(f"Current time: {datetime.now()}")
    execution_time = random.uniform(5, 10)
    time.sleep(execution_time)
    print("Start task completed successfully")

def task_1_function():
    """First processing task - Will succeed"""
    execution_time = random.uniform(5, 10)
    print(f"Executing Task 1 at {datetime.now()}")
    print(f"Processing data batch 1... (will take {execution_time:.2f} seconds)")
    time.sleep(execution_time)
    print(f"Task 1 completed successfully at {datetime.now()}")

def task_2_function():
    """Second processing task - Will FAIL intentionally"""
    execution_time = random.uniform(5, 10)
    print(f"Executing Task 2 at {datetime.now()}")
    print(f"Processing data batch 2... (will take {execution_time:.2f} seconds)")
    time.sleep(execution_time)
    print(f"ERROR: Task 2 encountered a critical error at {datetime.now()}")
    raise Exception("Task 2 failed due to data validation error - testing failure metadata")

def task_3_function():
    """Third processing task - Will succeed"""
    execution_time = random.uniform(5, 10)
    print(f"Executing Task 3 at {datetime.now()}")
    print(f"Processing data batch 3... (will take {execution_time:.2f} seconds)")
    time.sleep(execution_time)
    print(f"Task 3 completed successfully at {datetime.now()}")

def task_4_function():
    """Fourth processing task - Will succeed"""
    execution_time = random.uniform(5, 10)
    print(f"Executing Task 4 at {datetime.now()}")
    print(f"Processing data batch 4... (will take {execution_time:.2f} seconds)")
    time.sleep(execution_time)
    print(f"Task 4 completed successfully at {datetime.now()}")

dag = DAG(
    'disaster_recovery_dag_3',
    default_args=default_args,
    description='Disaster Recovery DAG 3 - Test DAG with Failure Scenario',
    schedule=None,  # Manual trigger only
    catchup=False,
    tags=['disaster-recovery', 'test-failure', 'metadata']
)

# Task definitions
start = PythonOperator(
    task_id='start_task',
    python_callable=start_task,
    dag=dag
)

task_1 = PythonOperator(
    task_id='process_data_batch_1',
    python_callable=task_1_function,
    dag=dag
)

task_2 = PythonOperator(
    task_id='process_data_batch_2_fail',
    python_callable=task_2_function,
    retries=0,  # No retries to ensure it fails immediately
    dag=dag
)

task_3 = PythonOperator(
    task_id='process_data_batch_3',
    python_callable=task_3_function,
    dag=dag
)

task_4 = PythonOperator(
    task_id='process_data_batch_4',
    python_callable=task_4_function,
    dag=dag
)

# Task dependencies
start >> task_1 >> task_2 >> [task_3, task_4]
