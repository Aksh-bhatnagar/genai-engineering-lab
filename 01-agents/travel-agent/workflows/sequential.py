class SequentialWorkflow:
    def __init__(self, agent, destination_tool):
        self.agent = agent
        self.destination_tool = destination_tool
    
    def run(self, country):
        try:
            destinations = self.destination_tool(country)
        
        except Exception as e:
            raise ValueError(f"Error retrieving destinations: {str(e)}")
        
        if not destinations:
            raise ValueError(
                f"No destination found for {country}"
            )
            
        prompt = f"""
            You are a travel recommendation expert.

            Country:
            {country}

            Available destinations:
            {destinations}

            Recommend the best destinations from this list.
            Explain your reasoning briefly.
            Do not invent destinations that are not present in the data.
            """
        
        response = self.agent.run(prompt)
        return response