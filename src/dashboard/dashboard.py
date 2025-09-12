import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import random
import threading
import time
from collections import deque

class TrafficAnalyticsDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("NeuroFlow AI - Traffic Management Dashboard")
        self.root.geometry("1200x800")
        
        # Data storage
        self.traffic_data = deque(maxlen=100)  # Keep last 100 data points
        self.system_running = False
        self.simulation_thread = None
        
        # Create the dashboard layout
        self.create_widgets()
        
        # Start updating the dashboard
        self.update_dashboard()
    
    def create_widgets(self):
        """Create the dashboard widgets"""
        # Main frame
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Title
        title_label = ttk.Label(main_frame, text="NeuroFlow AI - Smart Traffic Management", 
                               font=("Arial", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Control panel
        control_frame = ttk.LabelFrame(main_frame, text="System Control")
        control_frame.pack(fill=tk.X, pady=(0, 20))
        
        self.start_button = ttk.Button(control_frame, text="Start System", command=self.start_system)
        self.start_button.pack(side=tk.LEFT, padx=5, pady=5)
        
        self.stop_button = ttk.Button(control_frame, text="Stop System", command=self.stop_system)
        self.stop_button.pack(side=tk.LEFT, padx=5, pady=5)
        self.stop_button.config(state=tk.DISABLED)
        
        # Metrics frame
        metrics_frame = ttk.LabelFrame(main_frame, text="Real-Time Metrics")
        metrics_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Metrics display
        self.metrics_text = tk.Text(metrics_frame, height=8, state=tk.DISABLED)
        self.metrics_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Visualization frame
        viz_frame = ttk.LabelFrame(main_frame, text="Traffic Visualization")
        viz_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create matplotlib figures
        self.create_figures(viz_frame)
    
    def create_figures(self, parent):
        """Create matplotlib figures for visualization"""
        # Create a frame for the figures
        fig_frame = ttk.Frame(parent)
        fig_frame.pack(fill=tk.BOTH, expand=True)
        
        # Traffic density figure
        self.density_fig, self.density_ax = plt.subplots(figsize=(5, 4))
        self.density_canvas = FigureCanvasTkAgg(self.density_fig, fig_frame)
        self.density_canvas.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Queue length figure
        self.queue_fig, self.queue_ax = plt.subplots(figsize=(5, 4))
        self.queue_canvas = FigureCanvasTkAgg(self.queue_fig, fig_frame)
        self.queue_canvas.get_tk_widget().pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def start_system(self):
        """Start the traffic management system"""
        self.system_running = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        
        # Start simulation in a separate thread
        self.simulation_thread = threading.Thread(target=self.run_simulation)
        self.simulation_thread.daemon = True
        self.simulation_thread.start()
    
    def stop_system(self):
        """Stop the traffic management system"""
        self.system_running = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
    
    def run_simulation(self):
        """Run the traffic simulation"""
        time_step = 0
        while self.system_running:
            # Generate simulated traffic data
            data = self.generate_simulated_data(time_step)
            self.traffic_data.append(data)
            
            # Update every 1 second
            time.sleep(1)
            time_step += 1
    
    def generate_simulated_data(self, time_step):
        """Generate simulated traffic data"""
        # Simulate time of day effect
        hour = time_step % 24
        
        # Traffic density varies by time of day
        if 7 <= hour <= 9 or 17 <= hour <= 19:  # Rush hours
            base_density = 0.7
        elif 10 <= hour <= 16:  # Midday
            base_density = 0.5
        else:  # Night
            base_density = 0.2
        
        # Add some random variation
        variation = random.uniform(-0.1, 0.1)
        density = max(0.0, min(1.0, base_density + variation))
        
        # Queue length based on density
        queue_length = int(density * 20)
        
        # Waiting time based on queue length
        waiting_time = queue_length * 3
        
        return {
            'time': time_step,
            'hour': hour,
            'density': density,
            'queue_length': queue_length,
            'waiting_time': waiting_time,
            'vehicles_passed': random.randint(10, 50),
            'emergency_vehicles': random.random() < 0.05  # 5% chance
        }
    
    def update_dashboard(self):
        """Update the dashboard with new data"""
        # Update metrics display
        self.update_metrics()
        
        # Update visualizations
        self.update_visualizations()
        
        # Schedule next update
        self.root.after(1000, self.update_dashboard)  # Update every second
    
    def update_metrics(self):
        """Update the metrics display"""
        if not self.traffic_data:
            return
        
        # Get latest data
        latest = self.traffic_data[-1]
        
        # Prepare metrics text
        metrics_text = f"""System Time: {latest['time']}
Current Hour: {latest['hour']}:00
Traffic Density: {latest['density']:.2f}
Average Queue Length: {latest['queue_length']} vehicles
Average Waiting Time: {latest['waiting_time']} seconds
Vehicles Passed (last interval): {latest['vehicles_passed']}
Emergency Vehicle Detected: {'Yes' if latest['emergency_vehicles'] else 'No'}

System Status: {'RUNNING' if self.system_running else 'STOPPED'}
Data Points Collected: {len(self.traffic_data)}
"""
        
        # Update text widget
        self.metrics_text.config(state=tk.NORMAL)
        self.metrics_text.delete(1.0, tk.END)
        self.metrics_text.insert(tk.END, metrics_text)
        self.metrics_text.config(state=tk.DISABLED)
    
    def update_visualizations(self):
        """Update the data visualizations"""
        if len(self.traffic_data) < 2:
            return
        
        # Extract data for plotting
        times = [d['time'] for d in self.traffic_data]
        densities = [d['density'] for d in self.traffic_data]
        queue_lengths = [d['queue_length'] for d in self.traffic_data]
        
        # Update traffic density plot
        self.density_ax.clear()
        self.density_ax.plot(times, densities, 'b-', linewidth=2)
        self.density_ax.set_title("Traffic Density Over Time")
        self.density_ax.set_xlabel("Time")
        self.density_ax.set_ylabel("Density (0-1)")
        self.density_ax.grid(True, alpha=0.3)
        self.density_canvas.draw()
        
        # Update queue length plot
        self.queue_ax.clear()
        self.queue_ax.plot(times, queue_lengths, 'r-', linewidth=2)
        self.queue_ax.set_title("Queue Length Over Time")
        self.queue_ax.set_xlabel("Time")
        self.queue_ax.set_ylabel("Vehicles")
        self.queue_ax.grid(True, alpha=0.3)
        self.queue_canvas.draw()

# Main execution
if __name__ == "__main__":
    # Create the main window
    root = tk.Tk()
    
    # Create the dashboard
    dashboard = TrafficAnalyticsDashboard(root)
    
    # Start the GUI event loop
    root.mainloop()