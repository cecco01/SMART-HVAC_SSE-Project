"""
Create 3 CSVs: sensors.csv, relay.csv, hvac.csv
parameter: NUM_SESSIONS = 100

sensors.csv:
parameters: N_GP = 8, N_TEMP = 8
- uuid: unique identifier (increasing integer from 1 to NUM_SESSIONS)
- genPower1 to genPowerN_GP: real from 0 to 1000, 30% chance of being 0
- roomTemp1 to roomTempN_TEMP: real from 15 to 35
- outTemp1 to outTempN_TEMP: real from -10 to 40 obtained as outTemp = roomTemp + random int from -10 to 10

relay.csv:
parameters: N_RELAY = 8
- uuid: unique identifier (increasing integer from 1 to NUM_SESSIONS)
- power_solar1 to power_solarN_RELAY: real from 0 to genPoweri in sensors.csv with same uuid, 50% chance of being 0
- power_home1 to power_homeN_RELAY: if power_solari > 0 then power_solari, if power_solari == 0 then 50% chance 0 and 50% chance random real from 0 to 1000

hvac.csv:
parameters: N_HVAC = 8
- uuid: unique identifier (increasing integer from 1 to NUM_SESSIONS)
- targetTemp: real from 18 to 28
- timestamp: increasing timestamp to cover all the 2024 year with NUM_SESSIONS samples

labels.csv:
- uuid: unique identifier (increasing integer from 1 to NUM_SESSIONS)
- label: Off, LowPower, HighPower
"""

import csv
import random
from datetime import datetime, timedelta

# ============================================================================
# CONFIGURATION PARAMETERS - Edit these to change dataset generation behavior
# ============================================================================

# Number of sessions (rows) to generate
NUM_SESSIONS = 10000

# Number of sensors per type
N_GP = 8        # Number of genPower sensors
N_TEMP = 8      # Number of temperature sensors (roomTemp and outTemp pairs)
N_RELAY = 8     # Number of relay power sensors (power_solar and power_home pairs)
N_HVAC = 8      # Number of HVAC sensors

# Probability of null/zero values (0.0 = never null, 1.0 = always null)
GEN_POWER_NULL_PROB = 0.3    # 30% chance that genPower values are 0
POWER_SOLAR_NULL_PROB = 0.5  # 50% chance that power_solar values are 0
POWER_HOME_NULL_PROB = 0.5   # 50% chance that power_home values are 0 (when power_solar is 0)

# ============================================================================


def generate_sensors_csv(filename):
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        header = ['uuid'] + [f'genPower{i+1}' for i in range(N_GP)] + [f'roomTemp{i+1}' for i in range(N_TEMP)] + [f'outTemp{i+1}' for i in range(N_TEMP)]
        writer.writerow(header)

        for uuid in range(1, NUM_SESSIONS + 1):
            gen_powers = [round(random.uniform(0, 1000), 2) if random.random() > GEN_POWER_NULL_PROB else 0 for _ in range(N_GP)]
            room_temps = [round(random.uniform(15, 35), 2) for _ in range(N_TEMP)]
            out_temps = [round(room_temp + random.randint(-10, 10), 2) for room_temp in room_temps]
            row = [uuid] + gen_powers + room_temps + out_temps
            writer.writerow(row)


def generate_relay_csv(filename, sensors_data):
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        header = ['uuid'] + [f'power_solar{i+1}' for i in range(N_RELAY)] + [f'power_home{i+1}' for i in range(N_RELAY)]
        writer.writerow(header)

        for uuid in range(1, NUM_SESSIONS + 1):
            sensor_row = sensors_data[uuid - 1]
            gen_powers = sensor_row[1:1 + N_GP]
            power_solar = []
            power_home = []
            for gp in gen_powers:
                gp = float(gp)
                ps = round(random.uniform(0, gp), 2) if gp > 0 and random.random() > POWER_SOLAR_NULL_PROB else 0
                power_solar.append(ps)
                if ps > 0:
                    power_home.append(ps)
                else:
                    ph = 0 if random.random() < POWER_HOME_NULL_PROB else round(random.uniform(0, 1000), 2)
                    power_home.append(ph)
            row = [uuid] + power_solar + power_home
            writer.writerow(row)


def generate_hvac_csv(filename):
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        header = ['uuid', 'targetTemp', 'timestamp']
        writer.writerow(header)

        start_date = datetime(2024, 1, 1)
        delta = timedelta(days=365 / NUM_SESSIONS)

        for uuid in range(1, NUM_SESSIONS + 1):
            timestamp = start_date + (uuid - 1) * delta
            # targetTemp coherent with the timestamp month
            month = timestamp.month
            if month in [12, 1, 2]:  # Winter
                target_temp = round(random.uniform(20, 24), 2)
            elif month in [6, 7, 8]:  # Summer
                target_temp = round(random.uniform(22, 26), 2)
            else:  # Spring/Autumn
                target_temp = round(random.uniform(18, 28), 2)
            row = [uuid, target_temp, timestamp.strftime('%Y-%m-%d %H:%M:%S')]
            writer.writerow(row)


def generate_labels_csv(filename):
    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        header = ['uuid', 'label']
        writer.writerow(header)

        labels = ['Off', 'LowPower', 'HighPower']

        for uuid in range(1, NUM_SESSIONS + 1):
            label = random.choice(labels)
            row = [uuid, label]
            writer.writerow(row)


def main():
    sensors_filename = 'sensors.csv'
    relay_filename = 'relay.csv'
    hvac_filename = 'hvac.csv'
    labels_filename = 'labels.csv'

    generate_sensors_csv(sensors_filename)

    with open(sensors_filename, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        next(reader)  # Skip header
        sensors_data = list(reader)

    generate_relay_csv(relay_filename, sensors_data)
    generate_hvac_csv(hvac_filename)
    generate_labels_csv(labels_filename)


if __name__ == '__main__':
    main()
