class Conversation:
    def __init__(self):
        self.history = [{"role": "system", "content": None}]
        self.context = {
            "current_location": None,
            "previous_locations": []
        }
    
    def add_message(self, role: str, content: str):
        self.history.append({"role": role, "content": content})
    
    def get_history(self):
        return self.history
    
    def set_system_prompt(self, prompt):
        if self.history and self.history[0]["role"] == "system":
            self.history[0]["content"] = prompt

    def update_location(self, new_location: str):
        """Update current location and track previous ones"""
        if new_location and new_location != self.context["current_location"]:

            if self.context["current_location"]:
                if self.context["current_location"] not in self.context["previous_locations"]:
                    self.context["previous_locations"].append(self.context["current_location"])
            
            self.context["current_location"] = new_location
            return True
        return False
    
    def get_current_location(self):
        return self.context["current_location"]
    
    def get_context(self):
        return self.context.copy()