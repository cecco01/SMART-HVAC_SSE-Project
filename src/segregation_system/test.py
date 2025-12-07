from pandas import read_csv
from flask import Flask, request
from flask_restful import Resource, Api

import requests

import random
import time
import datetime
import threading

app = Flask(__name__)
api = Api(app)

def f():
    time.sleep(random.uniform(0.1, 2))
    return {'data': random.randint(1, 1000)}

class Segregation(Resource):
    def post(self):
        input_json = {'begin' : {'timestamp' : datetime.datetime.now().isoformat()}}
        data = f()
        # get human readable timestamp
        data['timestamp'] = datetime.datetime.now().isoformat()

        input_json['segregation'] = data
        # make a post to localhost:8082
        requests.post('http://localhost:8082/', json=input_json)
        
        return input_json, 201

api.add_resource(Segregation, '/')

def _async_post():
    try:
        requests.post('http://localhost:8081/')
    except Exception as e:
        print(f"Failed to send request: {e}")

def _periodic_post():
    while True:
        print("Sending message...")
        threading.Thread(target=_async_post, daemon=True).start()
        time.sleep(1)

if __name__ == '__main__':
    # Start periodic posting in background thread
    periodic_thread = threading.Thread(target=_periodic_post, daemon=True)
    periodic_thread.start()
    
    print("Starting seg system...")
    app.run(host='0.0.0.0', port=8081, debug=True)
    print("Seg system stopped.")
    