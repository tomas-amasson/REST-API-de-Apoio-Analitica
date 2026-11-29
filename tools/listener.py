import redis

comns = redis.Redis(host="redis_comns", port=6379, decode_responses=True)

back = comns.hgetall('comns')
back['id'] = str(int(back['id']) - 1)

while (True):
    string = comns.hgetall("comns")

    if (back['id'] != string['id']):
        print(string)
        back = string

