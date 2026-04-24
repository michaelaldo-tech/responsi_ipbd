from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.providers.postgres.hooks.postgres import PostgresHook
from datetime import datetime
import requests

# TASK 1: Memanggil API GET /articles
def fetch_api_data(**kwargs):
    response = requests.get("http://host.docker.internal:8000/articles")
    data = response.json()
    articles = data.get("articles", [])
    
    # Return value otomatis akan disimpan oleh Airflow di XCom
    return articles 

# TASK 2: Melakukan transformasi sederhana
def transform_data(**kwargs):
    ti = kwargs['ti']
    # Tarik data dari task fetch_api_data menggunakan XCom
    articles = ti.xcom_pull(task_ids='fetch_api_data')
    
    transformed_articles = []
    for item in articles:
        # Transformasi: memastikan format string tanggal aman untuk SQL
        dt_obj = datetime.fromisoformat(item['scraped_at'])
        item['scraped_at_clean'] = dt_obj.strftime('%Y-%m-%d %H:%M:%S')
        transformed_articles.append(item)
        
    return transformed_articles

# TASK 3: Memasukkan ke database
def load_to_db(**kwargs):
    ti = kwargs['ti']
    # Tarik data yang sudah bersih dari task transform_data
    articles = ti.xcom_pull(task_ids='transform_data')

    pg_hook = PostgresHook(postgres_conn_id='my_postgres_conn')
    
    # Buat tabel
    create_table_query = """
    CREATE TABLE IF NOT EXISTS wired_articles (
        id SERIAL PRIMARY KEY,
        title TEXT,
        url TEXT,
        description TEXT,
        author TEXT,
        scraped_at TIMESTAMP
    );
    """
    pg_hook.run(create_table_query)

    # Masukkan data
    insert_query = """
        INSERT INTO wired_articles (title, url, description, author, scraped_at)
        VALUES (%s, %s, %s, %s, %s)
    """
    for item in articles:
        pg_hook.run(insert_query, parameters=(
            item['title'], 
            item['url'], 
            item['description'], 
            item['author'], 
            item['scraped_at_clean']
        ))

# Definisi DAG
with DAG(
    dag_id='wired_pipeline_etl_dag', # Nama DAG diganti biar muncul fresh di UI
    start_date=datetime(2026, 4, 20),
    schedule='@daily',
    catchup=False
) as dag:

    # Bikin 3 Node terpisah
    t1 = PythonOperator(
        task_id='fetch_api_data',
        python_callable=fetch_api_data
    )

    t2 = PythonOperator(
        task_id='transform_data',
        python_callable=transform_data
    )

    t3 = PythonOperator(
        task_id='load_to_db',
        python_callable=load_to_db
    )

    # Menyambungkan Graph (T1 -> T2 -> T3)
    t1 >> t2 >> t3