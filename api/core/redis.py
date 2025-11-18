from redis.asyncio import StrictRedis

from config import config


class RedisConnection:
    '''
    Класс, представляющий подключение к redis.
    '''

    _instance = None
    def __new__(class_, *args, **kwargs):
        if not isinstance(class_._instance, class_):
            class_._instance = object.__new__(class_, *args, **kwargs)
        return class_._instance

    def __init__(self):
        self.redis_connection = StrictRedis(host=config.REDIS_HOST, port=config.REDIS_PORT)
