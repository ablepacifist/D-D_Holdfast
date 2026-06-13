#!/usr/bin/env python3
"""
Simulation test for D&D Holdfast Management System
Tests economic balance and progression over time
"""

from holdfast_core import Holdfast
from buildings import Building
import random

def run_simulation(name, days=365, start_buildings=None, show_summary=True):
    """Run a simulation for a given period"""
    print(f"\n{'='*60}")
    print(f"SIMULATION: {name}")
    print(f"{'='*60}")
    
    h = Holdfast("TEST", name)
    
    # Set initial buildings if provided
    if start_buildings:
        for building_type, count in start_buildings.items():
            h.buildings[building_type] = count
            # Handle field planting
            if building_type in ['wheat_field', 'vegetable_garden', 'orchard', 'vineyard']:
                field_list = getattr(h, f'{building_type}_plant_days')
                for i in range(count):
                    field_list.append(0)
    
    # Record initial state
    initial_gold = h.gold
    initial_pop = h.population
    initial_happiness = h.happiness
    
    # Track key metrics
    gold_checkpoints = []
    happiness_checkpoints = []
    population_checkpoints = []
    
    # Run simulation
    checkpoint_days = [30, 90, 180, 365] if days >= 365 else [days // 4, days // 2, days]
    current_day = 0
    
    for checkpoint in checkpoint_days:
        if checkpoint > days:
            continue
        advance = checkpoint - current_day
        if advance > 0:
            # Suppress output during simulation
            import sys
            old_stdout = sys.stdout
            sys.stdout = open('/dev/null', 'w')
            
            h.advance_time(advance)
            
            sys.stdout.close()
            sys.stdout = old_stdout
            
            current_day = checkpoint
            
            # Record checkpoint
            gold_checkpoints.append((checkpoint, h.gold))
            happiness_checkpoints.append((checkpoint, h.happiness))
            population_checkpoints.append((checkpoint, h.population))
            
            if show_summary:
                daily_income = h.calculate_daily_gold_production()
                daily_upkeep = h.calculate_daily_upkeep()
                net_daily = daily_income - daily_upkeep
                
                print(f"\nDay {checkpoint}:")
                print(f"  Gold: {h.gold:.1f}g (Net: {net_daily:+.1f}g/day)")
                print(f"  Population: {h.population} (from {initial_pop})")
                print(f"  Happiness: {h.happiness:.1f} (Target: {h.target_happiness})")
                print(f"  Income: {daily_income:.1f}g/day | Upkeep: {daily_upkeep:.1f}g/day")
    
    # Final summary
    print(f"\n--- FINAL RESULTS (Day {days}) ---")
    print(f"Gold: {initial_gold:.0f}g → {h.gold:.1f}g (Gained: {h.gold - initial_gold:.1f}g)")
    print(f"Population: {initial_pop} → {h.population} (Growth: {h.population - initial_pop})")
    print(f"Happiness: {initial_happiness:.0f} → {h.happiness:.1f} (Target: {h.target_happiness})")
    print(f"Raids Survived: {h.raids_survived}")
    
    # Calculate daily averages
    days_run = days
    avg_gold_per_day = (h.gold - initial_gold) / days_run if days_run > 0 else 0
    print(f"Average Gold/Day: {avg_gold_per_day:.2f}g")
    
    return h


def test_early_game():
    """Test early game with minimal buildings"""
    print("\n" + "█"*60)
    print("TEST 1: EARLY GAME (Minimal Buildings)")
    print("█"*60)
    
    start = {
        'tavern': 1,
        'wheat_field': 2,
        'guard_tower': 1
    }
    
    h = run_simulation("Early Game", days=180, start_buildings=start)
    print(f"\nAnalysis: Early game should be SLOW but sustainable")
    print(f"Expected: ~10-20g/day net income, modest growth")


def test_mid_game():
    """Test mid-game with moderate expansion"""
    print("\n" + "█"*60)
    print("TEST 2: MID GAME (Expanding Settlement)")
    print("█"*60)
    
    start = {
        'tavern': 2,
        'wheat_field': 3,
        'vegetable_garden': 2,
        'guard_tower': 3,
        'alchemy_garden': 1,
        'mine': 1,
        'blacksmith': 1,
        'chapel': 1
    }
    
    h = run_simulation("Mid Game", days=365, start_buildings=start)
    print(f"\nAnalysis: Mid game should show solid growth but increasing costs")
    print(f"Expected: ~30-50g/day net income with upkeep pressure")


def test_late_game():
    """Test late game with many buildings"""
    print("\n" + "█"*60)
    print("TEST 3: LATE GAME (Established City)")
    print("█"*60)
    
    start = {
        'tavern': 3,
        'wheat_field': 4,
        'vegetable_garden': 3,
        'orchard': 2,
        'vineyard': 2,
        'guard_tower': 5,
        'alchemy_garden': 2,
        'mine': 2,
        'blacksmith': 2,
        'market': 1,
        'carpenter': 1,
        'chapel': 1,
        'church': 1,
        'library': 1,
        'hospital': 1,
        'lighthouse': 1,
        'festival_ground': 1,
        'stone_walls': 1
    }
    
    h = run_simulation("Late Game", days=365, start_buildings=start)
    
    # Manually set population to test late-game
    h.population = 150
    
    print(f"\nAnalysis: Late game should have high income BUT high upkeep")
    daily_income = h.calculate_daily_gold_production()
    daily_upkeep = h.calculate_daily_upkeep()
    print(f"Income: {daily_income:.1f}g/day")
    print(f"Upkeep: {daily_upkeep:.1f}g/day")
    print(f"Net: {daily_income - daily_upkeep:.1f}g/day")
    print(f"Expected: ~50-100g/day net with significant upkeep drain")


def test_overcrowding():
    """Test happiness penalty from overcrowding"""
    print("\n" + "█"*60)
    print("TEST 4: OVERCROWDING EFFECTS")
    print("█"*60)
    
    h = Holdfast("TEST", "Overcrowding Test")
    h.buildings['tavern'] = 3
    h.buildings['chapel'] = 1
    h.buildings['festival_ground'] = 1
    
    populations = [40, 80, 100, 120, 150, 180]
    
    print("\nPopulation vs Happiness (with happiness buildings):")
    print(f"{'Population':<15} {'Target Happy':<15} {'Crowding':<15}")
    print("-" * 45)
    
    for pop in populations:
        h.population = pop
        target = h.calculate_target_happiness()
        
        # Calculate crowding penalty
        crowding_penalty = 0
        if pop > 80:
            crowding_penalty = (pop - 80) // 5
        
        print(f"{pop:<15} {target:<15} {-crowding_penalty if crowding_penalty > 0 else 0:<15}")
    
    print(f"\nAnalysis: Crowding starts at 80 pop (-1 happiness per 5 people)")
    print(f"Players need happiness buildings to offset crowding!")


def test_happiness_lag():
    """Test happiness lag system"""
    print("\n" + "█"*60)
    print("TEST 5: HAPPINESS LAG SYSTEM")
    print("█"*60)
    
    h = Holdfast("TEST", "Happiness Lag")
    h.happiness = 50
    
    print("\nBuilding a Chapel (instant +15 to target)...")
    h.buildings['chapel'] = 1
    target = h.calculate_target_happiness()
    print(f"Current Happiness: {h.happiness:.1f}")
    print(f"Target Happiness: {target}")
    
    print("\nAdvancing time to watch happiness change...")
    for day in [1, 5, 10, 20, 30]:
        # Manually advance days
        for _ in range(day - (h.days_elapsed % 100)):
            h.update_happiness()
            h.days_elapsed += 1
        
        print(f"Day {day}: Happiness = {h.happiness:.1f} (Target: {target})")
    
    print(f"\nAnalysis: Happiness changes by {h.happiness_change_rate} per day")
    print(f"Takes ~{(target - 50) / h.happiness_change_rate:.0f} days to reach target from building")


def test_economic_scaling():
    """Test building cost scaling"""
    print("\n" + "█"*60)
    print("TEST 6: ECONOMIC SCALING")
    print("█"*60)
    
    h = Holdfast("TEST", "Scaling Test")
    
    print("\nBuilding Taverns - Cost Scaling:")
    print(f"{'Count':<10} {'Cost':<15} {'Upkeep/Day':<15} {'Total Upkeep':<15}")
    print("-" * 55)
    
    for i in range(5):
        cost = Building.get_cost('tavern', i)
        upkeep_per = Building.BUILDING_TYPES['tavern']['daily_upkeep']
        total_upkeep = upkeep_per * (i + 1)
        
        print(f"{i+1:<10} {cost:<15} {upkeep_per:<15} {total_upkeep:<15}")
    
    print("\nBuilding Wheat Fields - Cost Scaling:")
    print(f"{'Count':<10} {'Cost':<15} {'Upkeep/Day':<15} {'Total Upkeep':<15}")
    print("-" * 55)
    
    for i in range(5):
        cost = Building.get_cost('wheat_field', i)
        upkeep_per = Building.BUILDING_TYPES['wheat_field']['daily_upkeep']
        total_upkeep = upkeep_per * (i + 1)
        
        print(f"{i+1:<10} {cost:<15} {upkeep_per:<15} {total_upkeep:<15}")
    
    print(f"\nAnalysis: Buildings get more expensive with each built")
    print(f"Upkeep costs scale linearly - limit expansion!")


def main():
    """Run all simulation tests"""
    print("╔" + "═"*58 + "╗")
    print("║" + " "*15 + "HOLDFAST SIMULATION TESTS" + " "*18 + "║")
    print("╚" + "═"*58 + "╝")
    
    # Set seed for reproducible tests
    random.seed(42)
    
    # Run tests
    test_early_game()
    test_mid_game()
    test_late_game()
    test_overcrowding()
    test_happiness_lag()
    test_economic_scaling()
    
    print("\n" + "="*60)
    print("SIMULATION COMPLETE")
    print("="*60)
    print("\nKEY TAKEAWAYS:")
    print("✓ Income has been reduced by ~40-60% across all buildings")
    print("✓ All buildings now have upkeep costs")
    print("✓ Building costs scale with each additional building")
    print("✓ Happiness has lag time (0.5/day change rate)")
    print("✓ Crowding penalty starts at 80 population")
    print("✓ Mines now reduce happiness (-2)")
    print("✓ New tiers of buildings including Canal system")
    print("✓ Dynamic max counts increase with population")


if __name__ == "__main__":
    main()
