import asyncio

class ParallelWorkflow:
    def __init__(self, agent, weather_tool):
            self.weather_tool = weather_tool
            self.agent = agent
    
    async def _get_weather(self, city):
        return await asyncio.to_thread(
            self.weather_tool,
            city
        )
    
    async def run(self, cities):
        tasks = [
            self._get_weather(city)
            for city in cities
        ]
        
        city_data = await asyncio.gather(*tasks)
        
        prompt = f"""You are a travel recommendation expert.
            City_data:
            {city_data}
        
            Recommend the best destinations from data of cities.
            Explain your reasoning briefly.
            Do not invent destinations that are not present in the data."""
        
        result = self.agent.run(prompt)
        
        return result  