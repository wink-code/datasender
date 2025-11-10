from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS
import os
from fastapi import FastAPI

INFLUXDB_CONFIG = {
    "url": "http://localhost:8086",
    "token": '4RkfUb1m2Fru2hf0iie-L9k-9-EGB73CLBRh8xI7PrCuIGu6BPIIb9bFAWzq-NTndTd7dau8JdheLf6Or0F-sQ==',
    "org": "DFMC"
}

def get_influxdb_client():
    client = InfluxDBClient(
        url=INFLUXDB_CONFIG["url"],
        token=INFLUXDB_CONFIG["token"],
        org=INFLUXDB_CONFIG["org"]
    )
    return client


app = FastAPI()

@app.post("/write")
async def write_data(data: dict):
    client = get_influxdb_client()
    write_api = client.write_api(write_options=SYNCHRONOUS)
    
    point = Point(data['measurement'])
    for tag_key, tag_value in data['tags'].items():
        point.tag(tag_key, tag_value)
    for field_key, field_value in data['fields'].items():
        point.field(field_key, field_value)
    point.time(data['timestamp'], WritePrecision.NS)
    
    write_api.write(bucket="test_writing", org=INFLUXDB_CONFIG["org"], record=point)
    client.close()
    
    return {"status": "success"}