import numpy as np
import random
from datetime import datetime, timedelta
from collections import deque

class TrafficPredictionEngine:
    def __init__(self):
        # Models for different time horizons
        self.short_term_model = None  # TransformerLSTM(horizon='15min')
        self.medium_term_model = None  # GraphConvNet(horizon='2hours')
        self.long_term_model = None  # AttentionSeq2Seq(horizon='24hours')
        self.event_impact_model = None  # EventAwareGNN()
        
        # Historical data storage
        self.historical_data = deque(maxlen=1000)  # Keep last 1000 data points
        self.scheduled_events = []
        
        # Simulation parameters
        self.simulation_time = 0
    
    def add_historical_data(self, timestamp, traffic_data):
        """Add traffic data to historical dataset"""
        self.historical_data.append({
            'timestamp': timestamp,
            'traffic_data': traffic_data
        })
    
    def schedule_event(self, event_time, event_type, impact_factor):
        """Schedule a future event that will impact traffic"""
        self.scheduled_events.append({
            'time': event_time,
            'type': event_type,
            'impact': impact_factor
        })
    
    def get_scheduled_events(self, horizon_hours=24):
        """Get scheduled events within the prediction horizon"""
        current_time = self.simulation_time
        future_time = current_time + horizon_hours * 60  # Convert to minutes
        
        events = []
        for event in self.scheduled_events:
            if current_time <= event['time'] <= future_time:
                events.append(event)
        
        return events
    
    def predict_traffic_patterns(self, current_state, time_horizon):
        """
        Predict traffic patterns for different time horizons
        time_horizon: prediction time in minutes
        """
        # Update simulation time
        self.simulation_time += 1
        
        # Short-term prediction (next 15 minutes)
        if time_horizon <= 15:
            return self._short_term_prediction(current_state)
        
        # Medium-term prediction (next 2 hours)
        elif time_horizon <= 120:
            return self._medium_term_prediction(current_state)
        
        # Long-term prediction (next 24 hours)
        else:
            return self._long_term_prediction(current_state)
    
    def _short_term_prediction(self, current_state):
        """Predict traffic for the next 15 minutes"""
        # For simulation, we'll use a simple extrapolation model
        prediction = {}
        
        # Base prediction on current state with some random variation
        for key, value in current_state.items():
            if isinstance(value, list):
                # For list values (like density distribution), predict each element
                predicted_values = []
                for v in value:
                    # Add some random variation (-10% to +10%)
                    variation = random.uniform(-0.1, 0.1)
                    predicted_value = max(0.0, min(1.0, v + variation))
                    predicted_values.append(predicted_value)
                prediction[key] = predicted_values
            elif isinstance(value, (int, float)):
                # For scalar values, add variation
                variation = random.uniform(-0.1, 0.1)
                prediction[key] = max(0, value + int(value * variation))
            else:
                prediction[key] = value
        
        return prediction
    
    def _medium_term_prediction(self, current_state):
        """Predict traffic for the next 2 hours"""
        # For medium-term, consider trends in historical data
        prediction = self._short_term_prediction(current_state)
        
        # Add some trend analysis based on historical data
        if len(self.historical_data) > 10:
            # Calculate average trend for density
            recent_data = list(self.historical_data)[-10:]
            density_trends = []
            
            for i in range(1, len(recent_data)):
                prev_density = recent_data[i-1]['traffic_data'].get('current_traffic_density', [0, 0, 0, 0])
                curr_density = recent_data[i]['traffic_data'].get('current_traffic_density', [0, 0, 0, 0])
                
                # Calculate trend for each direction
                trend = [curr - prev for curr, prev in zip(curr_density, prev_density)]
                density_trends.append(trend)
            
            # Average trend
            if density_trends:
                avg_trend = np.mean(density_trends, axis=0)
                
                # Apply trend to prediction
                current_density = prediction.get('current_traffic_density', [0, 0, 0, 0])
                predicted_density = [
                    max(0.0, min(1.0, d + t * 2))  # Scale trend for 2-hour prediction
                    for d, t in zip(current_density, avg_trend)
                ]
                prediction['current_traffic_density'] = predicted_density
        
        return prediction
    
    def _long_term_prediction(self, current_state):
        """Predict traffic for the next 24 hours"""
        # For long-term, consider cyclical patterns and scheduled events
        prediction = self._medium_term_prediction(current_state)
        
        # Adjust based on scheduled events
        events = self.get_scheduled_events(24)
        event_adjustment = 0
        
        for event in events:
            # Events increase traffic by their impact factor
            event_adjustment += event['impact']
        
        # Apply event adjustment to density
        if event_adjustment != 0:
            current_density = prediction.get('current_traffic_density', [0, 0, 0, 0])
            adjusted_density = [
                max(0.0, min(1.0, d + event_adjustment))
                for d in current_density
            ]
            prediction['current_traffic_density'] = adjusted_density
        
        # Consider time of day patterns
        hour = self.simulation_time % 24
        
        # Morning rush hour (7-10 AM) and evening rush hour (5-8 PM) have higher traffic
        if 7 <= hour <= 10 or 17 <= hour <= 20:
            # Increase density by 20%
            current_density = prediction.get('current_traffic_density', [0, 0, 0, 0])
            rush_hour_density = [min(1.0, d * 1.2) for d in current_density]
            prediction['current_traffic_density'] = rush_hour_density
        elif 22 <= hour or hour <= 6:
            # Night time has lower traffic
            current_density = prediction.get('current_traffic_density', [0, 0, 0, 0])
            night_density = [max(0.0, d * 0.5) for d in current_density]
            prediction['current_traffic_density'] = night_density
        
        return prediction
    
    def adjust_for_events(self, base_prediction, events):
        """Adjust predictions based on scheduled events"""
        adjusted_prediction = base_prediction.copy()
        
        total_impact = 0
        for event in events:
            total_impact += event['impact']
        
        # Apply total event impact to traffic density
        if total_impact != 0:
            current_density = adjusted_prediction.get('current_traffic_density', [0, 0, 0, 0])
            adjusted_density = [
                max(0.0, min(1.0, d + total_impact))
                for d in current_density
            ]
            adjusted_prediction['current_traffic_density'] = adjusted_density
        
        return adjusted_prediction

# Example usage
if __name__ == "__main__":
    prediction_engine = TrafficPredictionEngine()
    
    # Example current state
    current_state = {
        'current_traffic_density': [0.7, 0.3, 0.5, 0.2],
        'queue_lengths': [8, 3, 5, 2],
        'waiting_times': [45, 20, 30, 15],
        'neighboring_states': [0.6, 0.4, 0.3, 0.1, 0.8, 0.2, 0.4, 0.5, 0.5, 0.3, 0.6, 0.2],
        'time_features': [14, 3, 0, 0, 0, 0, 0, 0],  # 2 PM, Wednesday
        'pedestrian_count': [2, 0, 1, 3],
        'emergency_vehicles': [0],
        'public_transport_schedule': [1, 0, 1, 0]
    }
    
    # Add some historical data
    for i in range(20):
        timestamp = datetime.now() - timedelta(minutes=i*5)
        # Create varied historical data
        variation = random.uniform(-0.2, 0.2)
        historical_density = [
            max(0.0, min(1.0, d + variation))
            for d in current_state['current_traffic_density']
        ]
        historical_state = current_state.copy()
        historical_state['current_traffic_density'] = historical_density
        prediction_engine.add_historical_data(timestamp, historical_state)
    
    # Schedule a future event
    event_time = prediction_engine.simulation_time + 60  # 1 hour from now
    prediction_engine.schedule_event(event_time, "concert", 0.3)  # 30% increase in traffic
    
    # Make predictions
    short_term = prediction_engine.predict_traffic_patterns(current_state, 10)
    medium_term = prediction_engine.predict_traffic_patterns(current_state, 60)
    long_term = prediction_engine.predict_traffic_patterns(current_state, 360)  # 6 hours
    
    print("Current State:")
    print(f"  Traffic Density: {[f'{d:.2f}' for d in current_state['current_traffic_density']]}")
    
    print("\nShort-term Prediction (10 min):")
    print(f"  Traffic Density: {[f'{d:.2f}' for d in short_term['current_traffic_density']]}")
    
    print("\nMedium-term Prediction (60 min):")
    print(f"  Traffic Density: {[f'{d:.2f}' for d in medium_term['current_traffic_density']]}")
    
    print("\nLong-term Prediction (6 hours):")
    print(f"  Traffic Density: {[f'{d:.2f}' for d in long_term['current_traffic_density']]}")