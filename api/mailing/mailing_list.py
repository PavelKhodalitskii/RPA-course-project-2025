

class MailingList:
    def __init__(self, redis_client, list_name="mailing_list:subscribers"):
        self.redis = redis_client
        self.list_name = list_name
    
    async def add_subscriber(self, email):
        return await self.redis.sadd(self.list_name, email)
    
    async def remove_subscriber(self, email):
        return await self.redis.srem(self.list_name, email)
    
    async def is_subscribed(self, email):
        return await self.redis.sismember(self.list_name, email)
    
    async def get_all_subscribers(self):
        return await self.redis.smembers(self.list_name)
    
    async def get_count(self):
        return await self.redis.scard(self.list_name)
    
    async def update(self, emails):
        added = []

        for email in emails:
            if not await self.is_subscribed(email):            
                await self.add_subscriber(email)
                added.append(email)

        return added
        