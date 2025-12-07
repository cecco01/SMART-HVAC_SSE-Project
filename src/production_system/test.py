from pandas import read_csv
from flask import Flask, request
from flask_restful import Resource, Api

import random
import datetime
import time

app = Flask(__name__)
api = Api(app)

def f():
    time.sleep(random.uniform(0.1, 2))
    return {'data': random.randint(1, 1000)}

class Production(Resource):
    def post(self):
        input_json = request.get_json()
        data = f()
        data['timestamp'] = datetime.datetime.now().isoformat()

        input_json['production'] = data
        print("DONE", input_json)

        # convert iso timestamps to epoch for calculation
        steps = []
        for key in input_json:
            ts = datetime.datetime.fromisoformat(input_json[key]['timestamp'])
            steps.append((ts.timestamp(), key))
        steps = sorted(steps)

        for i in range(1, len(steps)):
            diff = steps[i][0] - steps[i-1][0]
            print(f"Time from {steps[i-1][1]} to {steps[i][1]}: {diff} seconds")

        print(f"Round trip time: {steps[-1][0] - steps[0][0]} seconds")
        return input_json, 201

api.add_resource(Production, '/')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8086, debug=True)