#!/usr/bin/env python3
"""
Setup script to initialize holdfast data
"""
from manager import HoldfastManager

def setup_test_data():
    manager = HoldfastManager()
    
    # Create Ramscoop experience holdfast
    ramscoop = manager.create_holdfast("Ramscoop experience", "Lockwood")
    ramscoop.days_elapsed = 43
    ramscoop.gold = 200
    ramscoop.population = 55  # Higher pop for chapel requirement
    ramscoop.buildings['tavern'] = 1
    ramscoop.buildings['guard_tower'] = 3
    ramscoop.buildings['vegetable_garden'] = 1
    ramscoop.buildings['chapel'] = 1
    ramscoop.buildings['blacksmith'] = 1
    ramscoop.buildings['carpenter'] = 1
    ramscoop.beer = 3
    ramscoop.tools = 2
    ramscoop.vegetable_garden_plant_days = [20]  # One garden planted 23 days ago
    
    # Create Alex test holdfast
    alex = manager.create_holdfast("Alex is the best", "Test Holdfast")
    alex.population = 50
    alex.gold = 1000
    alex.days_elapsed = 14
    alex.buildings['tavern'] = 1
    alex.buildings['guard_tower'] = 2
    alex.buildings['wheat_field'] = 2
    alex.buildings['vegetable_garden'] = 1
    alex.buildings['carpenter'] = 1
    alex.wheat_field_plant_days = [5, 10]  # Two fields planted
    alex.vegetable_garden_plant_days = [7]  # One garden planted
    alex.population_growth_history = [2, 1, 0, 3]  # Some growth history
    
    manager.save_to_csv()
    print("Test data created successfully!")

if __name__ == "__main__":
    setup_test_data()