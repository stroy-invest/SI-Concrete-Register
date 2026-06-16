import redis

r = redis.Redis(
    host="host.docker.internal",
    port=6379,
    decode_responses=True
)

r.set("material:CEMENT", "ITEM-000001")

value = r.get("material:CEMENT")

print(value)