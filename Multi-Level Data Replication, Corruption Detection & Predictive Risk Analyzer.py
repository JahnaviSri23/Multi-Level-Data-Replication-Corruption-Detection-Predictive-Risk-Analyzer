import random
import copy
import math

def generate_data():
    data = []
    for i in range(1, 16):
        item = {
            "zone": i,
            "metrics": {
                "traffic": random.randint(50, 200),
                "pollution": random.randint(20, 150),
                "energy": random.randint(30, 180)
            },
            "history": [random.randint(10, 100) for _ in range(5)]
        }
        data.append(item)
    return data

def personalize(data, roll):
    if roll % 2 == 0:
        data.reverse()
    else:
        data = data[3:] + data[:3]
    return data

def make_copies(data):
    assign = data
    shallow = copy.copy(data)
    deep = copy.deepcopy(data)
    return assign, shallow, deep

def custom_risk(t, p, e):
    return round(math.log(t + p + e) + math.sqrt(e), 2)

def mutate(data):
    data[0]["metrics"]["traffic"] += 100
    data[0]["history"].append(999)

    for item in data:
        t = item["metrics"]["traffic"]
        p = item["metrics"]["pollution"]
        e = item["metrics"]["energy"]
        item["risk"] = custom_risk(t, p, e)

def mean(values):
    return sum(values) / len(values)

def variance(values):
    m = mean(values)
    return sum((x - m) ** 2 for x in values) / len(values)

def correlation(x, y):
    mx = mean(x)
    my = mean(y)
    num = sum((x[i] - mx) * (y[i] - my) for i in range(len(x)))
    den1 = math.sqrt(sum((x[i] - mx) ** 2 for i in range(len(x))))
    den2 = math.sqrt(sum((y[i] - my) ** 2 for i in range(len(y))))
    return round(num / (den1 * den2), 3)

def analyze(data):
    traffic = [i["metrics"]["traffic"] for i in data]
    pollution = [i["metrics"]["pollution"] for i in data]
    energy = [i["metrics"]["energy"] for i in data]
    risks = [i["risk"] for i in data]

    m = mean(risks)
    std = math.sqrt(variance(risks))

    anomalies = []
    risky = []

    for item in data:
        if item["risk"] > m + std:
            anomalies.append(item["zone"])
        if item["risk"] > m:
            risky.append(item["zone"])

    clusters = []
    temp = []

    for z in risky:
        if not temp or z == temp[-1] + 1:
            temp.append(z)
        else:
            if len(temp) > 1:
                clusters.append(temp)
            temp = [z]

    if len(temp) > 1:
        clusters.append(temp)

    stability = round(1 / (variance(risks) + 1), 6)

    return anomalies, risky, clusters, stability, traffic, pollution, energy

def decision(leak, stability):
    if leak and stability < 0.02:
        return "Critical Failure"
    elif leak:
        return "High Corruption Risk"
    elif stability < 0.05:
        return "Moderate Risk"
    else:
        return "System Stable"

roll_no = 1641

data = generate_data()
data = personalize(data, roll_no)

print("BEFORE")
for i in data:
    print(i)

before = copy.deepcopy(data)

assign, shallow, deep = make_copies(data)

mutate(shallow)

print("\nAFTER")
print("\nOriginal")
for i in data:
    print(i)

print("\nShallow Copy")
for i in shallow:
    print(i)

print("\nDeep Copy")
for i in deep:
    print(i)

anomalies, risky, clusters, stability, traffic, pollution, energy = analyze(data)

corr = correlation(traffic, pollution)

print("\nTable")
print("Zone  Traffic Pollution Energy Risk")
for i in data:
    print(i["zone"], i["metrics"]["traffic"], i["metrics"]["pollution"], i["metrics"]["energy"], i["risk"])

print("\nMean Risk:", round(mean([i["risk"] for i in data]), 2))
print("Variance:", round(variance([i["risk"] for i in data]), 2))
print("Correlation:", corr)

print("Anomaly Zones:", anomalies)
print("Risky Zones:", risky)
print("Clusters:", clusters)

max_risk = max(i["risk"] for i in data)
min_risk = min(i["risk"] for i in data)

print("Tuple ->", (max_risk, min_risk, stability))

leak = before != data
print("Final Decision:", decision(leak, stability))

print("\nWhy shallow copy corrupts nested structures?")
print("Because outer list is copied but inner dictionaries and lists share references.")