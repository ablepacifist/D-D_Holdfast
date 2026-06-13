"""
CSV persistence and holdfast management for the D&D Holdfast Management System
"""

import csv
import os
from holdfast_core import Holdfast
from buildings import Building


class HoldfastManager:
    """Manages multiple holdfasts with CSV persistence"""
    
    def __init__(self, data_file: str = "holdfasts.csv"):
        self.data_file = data_file
        self.holdfasts = {}
        self.load_from_csv()
    
    def load_from_csv(self):
        """Load holdfasts from CSV file"""
        if not os.path.exists(self.data_file):
            return
        
        with open(self.data_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                group = row['group_name']
                h = Holdfast(group, row['holdfast_name'])
                
                h.base_gold_per_day = float(row['base_gold_per_day'])
                h.population = int(row['population'])
                h.castle_type = row['castle_type']
                h.gold = float(row['gold'])
                h.silver = int(row.get('silver', 0))
                h.days_elapsed = int(row['days_elapsed'])
                h.happiness = float(row.get('happiness', 50))
                h.target_happiness = float(row.get('target_happiness', 50))
                h.beer = int(row.get('beer', 0))
                h.grain = int(row.get('grain', 0))
                h.wine = int(row.get('wine', 0))
                h.tools = int(row.get('tools', 0))
                h.raids_survived = int(row.get('raids_survived', 0))
                
                # Load population growth history
                growth_history = row.get('population_growth_history', '')
                if growth_history:
                    h.population_growth_history = [int(g) for g in growth_history.split(';') if g]
                
                # Load buildings - handle both old and new building types
                for building_type in h.buildings.keys():
                    h.buildings[building_type] = int(row.get(building_type, 0))
                
                # Load plant days for different field types
                for field_type in ['wheat_field', 'vegetable_garden', 'orchard', 'vineyard']:
                    plant_days_key = f'{field_type}_plant_days'
                    if row.get(plant_days_key):
                        days_list = [int(d) for d in row[plant_days_key].split(';') if d]
                        setattr(h, plant_days_key, days_list)
                
                self.holdfasts[group] = h
    
    def save_to_csv(self):
        """Save all holdfasts to CSV file"""
        if not self.holdfasts:
            return
        
        # Dynamic fieldnames based on all building types
        building_fieldnames = list(Building.BUILDING_TYPES.keys())
        plant_days_fieldnames = [f'{field}_plant_days' for field in ['wheat_field', 'vegetable_garden', 'orchard', 'vineyard']]
        
        fieldnames = (['group_name', 'holdfast_name', 'base_gold_per_day', 'population', 
                      'castle_type', 'gold', 'silver', 'days_elapsed', 'happiness', 'target_happiness',
                      'beer', 'grain', 'wine', 'tools', 'raids_survived', 'population_growth_history'] + 
                     building_fieldnames + plant_days_fieldnames)
        
        with open(self.data_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for group, h in self.holdfasts.items():
                row = {
                    'group_name': h.group_name,
                    'holdfast_name': h.holdfast_name,
                    'base_gold_per_day': h.base_gold_per_day,
                    'population': h.population,
                    'castle_type': h.castle_type,
                    'gold': h.gold,
                    'silver': h.silver,
                    'days_elapsed': h.days_elapsed,
                    'happiness': getattr(h, 'happiness', 50),
                    'target_happiness': getattr(h, 'target_happiness', 50),
                    'beer': h.beer,
                    'grain': h.grain,
                    'wine': getattr(h, 'wine', 0),
                    'tools': getattr(h, 'tools', 0),
                    'raids_survived': getattr(h, 'raids_survived', 0),
                    'population_growth_history': ';'.join(map(str, getattr(h, 'population_growth_history', []))),
                }
                
                # Add all buildings
                for building_type in building_fieldnames:
                    row[building_type] = h.buildings.get(building_type, 0)
                
                # Add plant days for different field types
                for field_type in ['wheat_field', 'vegetable_garden', 'orchard', 'vineyard']:
                    plant_days_key = f'{field_type}_plant_days'
                    plant_days = getattr(h, plant_days_key, [])
                    row[plant_days_key] = ';'.join(map(str, plant_days))
                
                writer.writerow(row)
        
        print(f"💾 Saved to {self.data_file}")
    
    def create_holdfast(self, group_name: str, holdfast_name: str = "Lockwood") -> Holdfast:
        """Create a new holdfast"""
        h = Holdfast(group_name, holdfast_name)
        self.holdfasts[group_name] = h
        return h
    
    def get_holdfast(self, group_name: str) -> Holdfast:
        """Get a holdfast by group name"""
        return self.holdfasts.get(group_name)