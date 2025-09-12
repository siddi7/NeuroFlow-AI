import numpy as np
import random
from collections import deque
import json

class TrafficIntersectionAgent:
    def __init__(self, intersection_id, neighboring_agents=None):
        self.agent_id = intersection_id
        self.neighbors = neighboring_agents if neighboring_agents else []
        self.state_space = self.define_state_space()
        self.action_space = self.define_action_space()
        
        # Q-learning parameters
        self.q_table = {}
        self.learning_rate = 0.1
        self.discount_factor = 0.95
        self.epsilon = 1.0
        self.epsilon_decay = 0.995
        self.epsilon_min = 0.01
        
        # Traffic state tracking
        self.current_state = None
        self.previous_state = None
        self.previous_action = None
        self.total_reward = 0
        
    def define_state_space(self):
        """Define the state space for the traffic intersection"""
        return {
            'current_traffic_density': (4,),  # 4 directions: North, South, East, West
            'queue_lengths': (4,),
            'waiting_times': (4,),
            'neighboring_states': (12,),  # 3 neighbors × 4 directions
            'time_features': (8,),  # hour, day, weather, events
            'pedestrian_count': (4,),
            'emergency_vehicles': (1,),
            'public_transport_schedule': (4,)
        }
    
    def define_action_space(self):
        """Define the action space for the traffic intersection"""
        return {
            'phase_duration': [30, 45, 60, 90, 120],  # seconds
            'phase_sequence': ['NS_EW', 'NS_left', 'EW_left', 'pedestrian'],
            'priority_override': ['emergency', 'public_transport', 'none'],
            'adaptive_timing': ['extend', 'reduce', 'maintain']
        }
    
    def get_state_key(self, state):
        """Convert state to a hashable key for Q-table"""
        # Simplified state representation for Q-table
        density_key = tuple([int(d * 10) for d in state.get('current_traffic_density', [0, 0, 0, 0])])
        queue_key = tuple([int(q) for q in state.get('queue_lengths', [0, 0, 0, 0])])
        return str(density_key + queue_key)
    
    def get_action_key(self, action):
        """Convert action to a hashable key"""
        return str(action)
    
    def initialize_q_value(self, state_key):
        """Initialize Q-values for a new state"""
        if state_key not in self.q_table:
            # Initialize with random values for each possible action combination
            self.q_table[state_key] = {}
            for duration in self.action_space['phase_duration']:
                for sequence in self.action_space['phase_sequence']:
                    for priority in self.action_space['priority_override']:
                        for timing in self.action_space['adaptive_timing']:
                            action_key = str({
                                'phase_duration': duration,
                                'phase_sequence': sequence,
                                'priority_override': priority,
                                'adaptive_timing': timing
                            })
                            self.q_table[state_key][action_key] = random.uniform(0, 1)
    
    def select_action(self, state):
        """Select action using epsilon-greedy policy"""
        state_key = self.get_state_key(state)
        self.initialize_q_value(state_key)
        
        # Epsilon-greedy action selection
        if random.random() < self.epsilon:
            # Random action
            action = {
                'phase_duration': random.choice(self.action_space['phase_duration']),
                'phase_sequence': random.choice(self.action_space['phase_sequence']),
                'priority_override': random.choice(self.action_space['priority_override']),
                'adaptive_timing': random.choice(self.action_space['adaptive_timing'])
            }
        else:
            # Greedy action (best known action)
            action_key = max(self.q_table[state_key], key=self.q_table[state_key].get)
            action = eval(action_key)  # Convert string back to dict
        
        return action
    
    def calculate_reward(self, state, action, next_state):
        """Calculate reward based on traffic flow improvement"""
        # Reward function - higher is better
        # Minimize waiting time and queue length, maximize traffic flow
        current_queue_lengths = state.get('queue_lengths', [0, 0, 0, 0])
        next_queue_lengths = next_state.get('queue_lengths', [0, 0, 0, 0])
        
        current_waiting_times = state.get('waiting_times', [0, 0, 0, 0])
        next_waiting_times = next_state.get('waiting_times', [0, 0, 0, 0])
        
        # Reward is positive if queues and waiting times decrease
        queue_improvement = sum(current_queue_lengths) - sum(next_queue_lengths)
        waiting_time_improvement = sum(current_waiting_times) - sum(next_waiting_times)
        
        # Normalize reward
        reward = (queue_improvement + waiting_time_improvement) / 10.0
        
        # Bonus for handling emergency vehicles
        if action['priority_override'] == 'emergency' and state.get('emergency_vehicles', [0])[0] > 0:
            reward += 10
        
        # Penalty for very short or very long signal phases
        if action['phase_duration'] < 45:
            reward -= 2
        elif action['phase_duration'] > 120:
            reward -= 2
            
        return reward
    
    def update_q_table(self, state, action, reward, next_state):
        """Update Q-table using Q-learning update rule"""
        state_key = self.get_state_key(state)
        next_state_key = self.get_state_key(next_state)
        action_key = self.get_action_key(action)
        
        self.initialize_q_value(state_key)
        self.initialize_q_value(next_state_key)
        
        # Q-learning update
        best_next_action_value = max(self.q_table[next_state_key].values()) if self.q_table[next_state_key] else 0
        current_q_value = self.q_table[state_key][action_key]
        
        new_q_value = current_q_value + self.learning_rate * (
            reward + self.discount_factor * best_next_action_value - current_q_value
        )
        
        self.q_table[state_key][action_key] = new_q_value
        
        # Decay epsilon
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay
    
    def step(self, state, next_state):
        """Perform one step of the agent's decision-making process"""
        if self.previous_state is not None and self.previous_action is not None:
            # Calculate reward for previous action
            reward = self.calculate_reward(self.previous_state, self.previous_action, state)
            self.total_reward += reward
            
            # Update Q-table
            self.update_q_table(self.previous_state, self.previous_action, reward, state)
        
        # Select new action
        action = self.select_action(state)
        
        # Store current state and action for next update
        self.previous_state = state
        self.previous_action = action
        self.current_state = state
        
        return action
    
    def get_neighbors_info(self):
        """Get information from neighboring agents (simplified)"""
        # In a real implementation, this would communicate with other agents
        return {
            'neighbor_count': len(self.neighbors),
            'neighbor_ids': self.neighbors
        }
    
    def save_model(self, filepath):
        """Save the Q-table to a file"""
        with open(filepath, 'w') as f:
            json.dump(self.q_table, f)
    
    def load_model(self, filepath):
        """Load the Q-table from a file"""
        try:
            with open(filepath, 'r') as f:
                self.q_table = json.load(f)
        except FileNotFoundError:
            print(f"Model file {filepath} not found. Starting with empty Q-table.")

if __name__ == "__main__":
    # Example usage
    agent = TrafficIntersectionAgent("intersection_1", ["intersection_2", "intersection_3"])
    
    # Example state
    state = {
        'current_traffic_density': [0.7, 0.3, 0.5, 0.2],
        'queue_lengths': [8, 3, 5, 2],
        'waiting_times': [45, 20, 30, 15],
        'neighboring_states': [0.6, 0.4, 0.3, 0.1, 0.8, 0.2, 0.4, 0.5, 0.5, 0.3, 0.6, 0.2],
        'time_features': [14, 3, 0, 0, 0, 0, 0, 0],  # 2 PM, Wednesday
        'pedestrian_count': [2, 0, 1, 3],
        'emergency_vehicles': [0],
        'public_transport_schedule': [1, 0, 1, 0]
    }
    
    # Next state (after some time)
    next_state = {
        'current_traffic_density': [0.6, 0.2, 0.4, 0.1],
        'queue_lengths': [6, 2, 3, 1],
        'waiting_times': [35, 15, 20, 10],
        'neighboring_states': [0.5, 0.3, 0.2, 0.1, 0.7, 0.1, 0.3, 0.4, 0.4, 0.2, 0.5, 0.1],
        'time_features': [14, 3, 0, 0, 0, 0, 0, 0],
        'pedestrian_count': [1, 0, 0, 2],
        'emergency_vehicles': [0],
        'public_transport_schedule': [1, 0, 1, 0]
    }
    
    # Agent makes a decision
    action = agent.step(state, next_state)
    print(f"Selected action: {action}")
    print(f"Total reward: {agent.total_reward}")