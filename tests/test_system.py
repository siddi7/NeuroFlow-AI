"""
Test suite for the NeuroFlow AI Smart Traffic Management System
"""

import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.ai.traffic_agent import TrafficIntersectionAgent
from src.sensors.traffic_perception import TrafficPerceptionEngine
from src.models.prediction_engine import TrafficPredictionEngine

class TestTrafficAgent(unittest.TestCase):
    def setUp(self):
        self.agent = TrafficIntersectionAgent("test_intersection", ["neighbor_1", "neighbor_2"])
    
    def test_agent_initialization(self):
        """Test that the agent initializes correctly"""
        self.assertEqual(self.agent.agent_id, "test_intersection")
        self.assertEqual(len(self.agent.neighbors), 2)
        self.assertIsNotNone(self.agent.q_table)
    
    def test_state_action_spaces(self):
        """Test that state and action spaces are defined"""
        self.assertIn('current_traffic_density', self.agent.state_space)
        self.assertIn('phase_duration', self.agent.action_space)
    
    def test_action_selection(self):
        """Test that the agent can select actions"""
        state = {
            'current_traffic_density': [0.5, 0.3, 0.7, 0.2],
            'queue_lengths': [5, 3, 8, 2],
            'waiting_times': [30, 20, 45, 15],
            'neighboring_states': [0.4, 0.2, 0.6, 0.1, 0.5, 0.3, 0.7, 0.2, 0.3, 0.1, 0.4, 0.1],
            'time_features': [0.5, 0.3, 0, 0, 0, 0, 0, 0],
            'pedestrian_count': [2, 1, 3, 0],
            'emergency_vehicles': [0],
            'public_transport_schedule': [1, 0, 1, 0]
        }
        
        action = self.agent.select_action(state)
        self.assertIn(action['phase_duration'], self.agent.action_space['phase_duration'])
        self.assertIn(action['phase_sequence'], self.agent.action_space['phase_sequence'])

class TestTrafficPerception(unittest.TestCase):
    def setUp(self):
        self.perception_engine = TrafficPerceptionEngine()
    
    def test_perception_engine_initialization(self):
        """Test that the perception engine initializes correctly"""
        self.assertIsNotNone(self.perception_engine)
        self.assertIsNotNone(self.perception_engine.traffic_patterns)
    
    def test_process_camera_feed(self):
        """Test that the perception engine can process camera feeds"""
        traffic_state = self.perception_engine.process_camera_feed()
        
        self.assertIsNotNone(traffic_state)
        self.assertIsInstance(traffic_state.vehicle_count, int)
        self.assertIsInstance(traffic_state.pedestrian_count, int)
        self.assertIsInstance(traffic_state.emergency_present, bool)
        self.assertEqual(len(traffic_state.density_distribution), 4)
        self.assertEqual(len(traffic_state.queue_lengths), 4)

class TestPredictionEngine(unittest.TestCase):
    def setUp(self):
        self.prediction_engine = TrafficPredictionEngine()
    
    def test_prediction_engine_initialization(self):
        """Test that the prediction engine initializes correctly"""
        self.assertIsNotNone(self.prediction_engine)
    
    def test_short_term_prediction(self):
        """Test short-term traffic prediction"""
        current_state = {
            'current_traffic_density': [0.7, 0.3, 0.5, 0.2],
            'queue_lengths': [8, 3, 5, 2],
            'waiting_times': [45, 20, 30, 15],
            'neighboring_states': [0.6, 0.4, 0.3, 0.1, 0.8, 0.2, 0.4, 0.5, 0.5, 0.3, 0.6, 0.2],
            'time_features': [14, 3, 0, 0, 0, 0, 0, 0],
            'pedestrian_count': [2, 0, 1, 3],
            'emergency_vehicles': [0],
            'public_transport_schedule': [1, 0, 1, 0]
        }
        
        prediction = self.prediction_engine.predict_traffic_patterns(current_state, 10)
        self.assertIsNotNone(prediction)
        self.assertIn('current_traffic_density', prediction)

if __name__ == '__main__':
    unittest.main()