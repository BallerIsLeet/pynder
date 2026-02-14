import json

fingerprints: dict= None
with open("./android_fingerprints.json") as json_file:
    fingerprints = json.load(json_file)