"""
NeuroFlow AI - Smart Traffic Management System
============================================

An AI-based traffic management system that uses multi-agent reinforcement learning
to optimize signal timings and reduce congestion in urban areas.

Main components:
1. Traffic agents (multi-agent reinforcement learning)
2. Perception engine (computer vision and sensor fusion)
3. Prediction engine (traffic forecasting)
4. Dashboard (visualization and control)

This is the main entry point for the application.
"""

import sys
import os
import argparse
from src.traffic_management_system import SmartTrafficManagementSystem
from src.dashboard.dashboard import TrafficAnalyticsDashboard
import tkinter as tk

def run_simulation(intersections=3, steps=50):
    """Run the traffic management simulation"""
    print("NeuroFlow AI - Smart Traffic Management System")
    print("=" * 50)
    
    # Create intersection IDs
    intersection_ids = [f"intersection_{i+1}" for i in range(intersections)]
    
    # Create the traffic management system
    traffic_system = SmartTrafficManagementSystem(intersection_ids)
    
    # Run the simulation
    traffic_system.run_simulation(steps=steps)

def run_dashboard():
    """Run the traffic analytics dashboard"""
    print("Starting NeuroFlow AI Dashboard...")
    
    # Create the main window
    root = tk.Tk()
    
    # Create the dashboard
    dashboard = TrafficAnalyticsDashboard(root)
    
    # Start the GUI event loop
    root.mainloop()

def main():
    """Main entry point for the application"""
    parser = argparse.ArgumentParser(description="NeuroFlow AI - Smart Traffic Management System")
    parser.add_argument("--mode", choices=["simulation", "dashboard"], 
                       default="simulation", help="Run mode: simulation or dashboard")
    parser.add_argument("--intersections", type=int, default=3, 
                       help="Number of intersections in simulation")
    parser.add_argument("--steps", type=int, default=50, 
                       help="Number of simulation steps")
    
    args = parser.parse_args()
    
    if args.mode == "simulation":
        run_simulation(args.intersections, args.steps)
    elif args.mode == "dashboard":
        run_dashboard()

if __name__ == "__main__":
    main()