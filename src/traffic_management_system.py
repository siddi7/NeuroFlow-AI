import time
import json
import random
from datetime import datetime
from src.ai.traffic_agent import TrafficIntersectionAgent
from src.sensors.traffic_perception import TrafficPerceptionEngine
from src.models.prediction_engine import TrafficPredictionEngine

class SmartTrafficManagementSystem:
    def __init__(self, intersection_ids):
        self.intersection_ids = intersection_ids
        self.agents = {}
        self.perception_engine = TrafficPerceptionEngine()
        self.prediction_engine = TrafficPredictionEngine()
        self.system_time = 0
        self.traffic_data_history = []
        
        # Initialize agents for each intersection
        for intersection_id in intersection_ids:
            # For simplicity, we'll assume all intersections are connected
            neighbors = [id for id in intersection_ids if id != intersection_id]
            self.agents[intersection_id] = TrafficIntersectionAgent(intersection_id, neighbors)
    
    def collect_traffic_data(self):
        """Collect traffic data from all intersections"""
        traffic_data = {}
        
        for intersection_id in self.intersection_ids:
            # In a real system, this would collect data from cameras/sensors at each intersection
            # For simulation, we'll generate data using our perception engine
            state = self.perception_engine.process_camera_feed()
            
            # Convert to the format expected by our agents
            traffic_data[intersection_id] = {
                'current_traffic_density': state.density_distribution,
                'queue_lengths': state.queue_lengths,
                'waiting_times': [q * 5 for q in state.queue_lengths],  # Simulate waiting times
                'neighboring_states': self._get_neighbor_states(intersection_id),
                'time_features': self._get_time_features(),
                'pedestrian_count': [state.pedestrian_count // 4] * 4,  # Distribute among directions
                'emergency_vehicles': [1 if state.emergency_present else 0],
                'public_transport_schedule': [random.randint(0, 1) for _ in range(4)]
            }
        
        return traffic_data
    
    def _get_neighbor_states(self, intersection_id):
        """Get traffic states from neighboring intersections"""
        neighbor_states = []
        agent = self.agents[intersection_id]
        
        # For up to 3 neighbors, get their traffic density
        for i, neighbor_id in enumerate(agent.neighbors[:3]):  # Limit to 3 neighbors
            if neighbor_id in self.agents:
                # In a real system, this would be actual data from the neighbor
                # For simulation, we'll generate some related data
                neighbor_density = [
                    random.uniform(0.1, 0.9) for _ in range(4)
                ]
                neighbor_states.extend(neighbor_density)
            else:
                # If neighbor doesn't exist, fill with zeros
                neighbor_states.extend([0, 0, 0, 0])
        
        # If we have fewer than 3 neighbors, pad with zeros
        while len(neighbor_states) < 12:
            neighbor_states.extend([0, 0, 0, 0])
        
        return neighbor_states[:12]  # Ensure exactly 12 values
    
    def _get_time_features(self):
        """Get time-related features"""
        # Simulate time features: hour, day of week, etc.
        hour = self.system_time % 24
        day_of_week = (self.system_time // 24) % 7
        
        # Simplified time features (8 values as expected by our model)
        return [
            hour / 24.0,  # Normalized hour
            day_of_week / 7.0,  # Normalized day of week
            0,  # Weather (simplified)
            0,  # Events (simplified)
            0, 0, 0, 0  # Additional time features
        ]
    
    def optimize_traffic_signals(self, traffic_data):
        """Optimize traffic signals using AI agents"""
        actions = {}
        
        # For each intersection, let the agent decide on signal timing
        for intersection_id, state in traffic_data.items():
            agent = self.agents[intersection_id]
            
            # Get next state prediction for learning
            next_state = self.prediction_engine.predict_traffic_patterns(state, 15)  # 15-min prediction
            
            # Agent selects action based on current state
            action = agent.step(state, next_state)
            actions[intersection_id] = action
            
            # Add data to prediction engine for future predictions
            timestamp = datetime.now()
            self.prediction_engine.add_historical_data(timestamp, state)
        
        return actions
    
    def execute_actions(self, actions):
        """Execute the selected actions (in a real system, this would control traffic signals)"""
        print(f"\n--- System Time: {self.system_time} ---")
        print("Traffic Signal Adjustments:")
        
        for intersection_id, action in actions.items():
            print(f"  Intersection {intersection_id}:")
            print(f"    Phase Duration: {action['phase_duration']} seconds")
            print(f"    Phase Sequence: {action['phase_sequence']}")
            print(f"    Priority Override: {action['priority_override']}")
            print(f"    Adaptive Timing: {action['adaptive_timing']}")
    
    def run_simulation_step(self):
        """Run one step of the traffic management simulation"""
        # 1. Collect traffic data
        traffic_data = self.collect_traffic_data()
        
        # 2. Optimize traffic signals
        actions = self.optimize_traffic_signals(traffic_data)
        
        # 3. Execute actions
        self.execute_actions(actions)
        
        # 4. Update system time
        self.system_time += 1
        
        # 5. Store data for analysis
        self.traffic_data_history.append({
            'time': self.system_time,
            'traffic_data': traffic_data,
            'actions': actions
        })
        
        return traffic_data, actions
    
    def run_simulation(self, steps=10):
        """Run the traffic management simulation for a number of steps"""
        print("Starting Smart Traffic Management System Simulation")
        print("=" * 50)
        
        for step in range(steps):
            traffic_data, actions = self.run_simulation_step()
            
            # Print some summary statistics
            # Get fresh traffic data for vehicle count
            vehicle_counts = []
            for _ in range(len(self.intersection_ids)):
                state = self.perception_engine.process_camera_feed()
                vehicle_counts.append(state.vehicle_count)
            total_vehicles = sum(vehicle_counts)
            
            print(f"  Total vehicles detected: {total_vehicles}")
            
            # Wait a bit to simulate real-time processing
            time.sleep(0.5)
        
        print("\n" + "=" * 50)
        print("Simulation completed")
        
        # Print final statistics
        self.print_system_summary()
    
    def print_system_summary(self):
        """Print a summary of the system's performance"""
        if not self.traffic_data_history:
            print("No data available for summary")
            return
        
        print("\nSystem Performance Summary:")
        print("-" * 30)
        
        # Calculate average traffic density
        total_density = 0
        count = 0
        
        for record in self.traffic_data_history:
            for intersection_data in record['traffic_data'].values():
                total_density += sum(intersection_data['current_traffic_density'])
                count += len(intersection_data['current_traffic_density'])
        
        avg_density = total_density / count if count > 0 else 0
        print(f"Average Traffic Density: {avg_density:.2f}")
        
        # Count emergency vehicle responses
        emergency_responses = 0
        for record in self.traffic_data_history:
            for intersection_data in record['traffic_data'].values():
                if intersection_data['emergency_vehicles'][0] == 1:
                    emergency_responses += 1
        
        print(f"Emergency Vehicle Responses: {emergency_responses}")
        
        # Count adaptive timing adjustments
        adaptive_changes = 0
        for record in self.traffic_data_history:
            for action in record['actions'].values():
                if action['adaptive_timing'] != 'maintain':
                    adaptive_changes += 1
        
        print(f"Adaptive Timing Adjustments: {adaptive_changes}")

# Example usage
if __name__ == "__main__":
    # Create a traffic management system with 3 intersections
    intersection_ids = ["intersection_1", "intersection_2", "intersection_3"]
    traffic_system = SmartTrafficManagementSystem(intersection_ids)
    
    # Run a simulation for 20 steps
    traffic_system.run_simulation(steps=20)