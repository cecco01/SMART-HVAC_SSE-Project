from pandas import read_csv
from flask import Flask, request
from flask_restful import Resource, Api

import random
import datetime
import time
import requests

app = Flask(__name__)
api = Api(app)

def f():
    time.sleep(random.uniform(0.1, 2))
    return {'data': random.randint(1, 1000)}

class Development(Resource):
    def post(self):
        input_json = request.get_json()
        data = f()
        data['timestamp'] = datetime.datetime.now().isoformat()

        input_json['development'] = data
        requests.post('http://localhost:8083/', json=input_json)

        return input_json, 201

api.add_resource(Development, '/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8082, debug=True)