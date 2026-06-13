"""
Holdfast class and core game mechanics for the D&D Holdfast Management System
"""

import random
from buildings import Building


class Holdfast:
    """Represents a player-owned holdfast/fief"""
    
    def __init__(self, group_name: str, holdfast_name: str = "Lockwood"):
        self.group_name = group_name
        self.holdfast_name = holdfast_name
        
        # Base stats
        self.base_gold_per_day = 40
        self.population = 40
        self.castle_type = "wood_fort"
        
        # Buildings count - initialize all building types
        self.buildings = {building_type: 0 for building_type in Building.BUILDING_TYPES.keys()}
        
        # Resources
        self.gold = 0
        self.silver = 0
        self.happiness = 50  # Current happiness (displayed to player)
        self.target_happiness = 50  # Target happiness from buildings
        self.happiness_change_rate = 0.5  # Happiness changes by 0.5 per day towards target
        
        # Time tracking
        self.days_elapsed = 0
        self.last_production_check = 0
        self.wheat_field_plant_days = []  # Track when each field was planted
        self.vegetable_garden_plant_days = []
        self.orchard_plant_days = []
        self.vineyard_plant_days = []
        
        # Production tracking
        self.alchemy_ingredients = {}
        self.foraging_ingredients = {}
        self.beer = 0
        self.grain = 0
        self.wine = 0
        self.tools = 0
        self.last_population_growth = 0
        self.population_growth_history = []  # Track growth over time
        self.last_raid_check = 0
        self.raids_survived = 0
    
    def calculate_protection(self) -> float:
        """
        Calculate holdfast protection rating
        Protection = Base + Buildings + Castle - Population Penalty - Wealth Target Penalty
        """
        base_protection = 50
        
        # Castle type bonus
        castle_bonus = {'wood_fort': 0, 'stone_fort': 30, 'stone_castle': 80}.get(self.castle_type, 0)
        
        # Guard towers and other defensive buildings
        gt_bonus = self.buildings['guard_tower'] * 10
        blacksmith_bonus = self.buildings['blacksmith'] * 5  # Tools help with defense
        walls_bonus = self.buildings['stone_walls'] * 30
        keep_bonus = self.buildings['castle_keep'] * 50
        
        # Large populations are harder to defend (1 point penalty per 5 people over 50)
        population_penalty = max(0, (self.population - 50) / 5)
        
        # Daily gold production makes you a target (reduces protection)
        daily_gold = self.calculate_daily_gold_production()
        wealth_penalty = daily_gold / 20
        
        protection = (base_protection + castle_bonus + gt_bonus + blacksmith_bonus + 
                     walls_bonus + keep_bonus - population_penalty - wealth_penalty)
        
        return max(0, protection)  # Can't go below 0
    
    def calculate_target_happiness(self) -> int:
        """
        Calculate target happiness from buildings and other factors
        Target happiness changes gradually over time (lag system)
        """
        happiness = 50  # Base happiness
        
        # Add happiness from buildings
        for building_type, count in self.buildings.items():
            building_info = Building.BUILDING_TYPES.get(building_type, {})
            happiness += building_info.get('happiness', 0) * count
        
        # Crowding penalty - starts at 80 population
        if self.population > 80:
            # -1 happiness per 5 people over 80
            crowding_penalty = (self.population - 80) // 5
            happiness -= crowding_penalty
        
        return max(0, min(100, happiness))  # Cap between 0-100
    
    def update_happiness(self):
        """
        Update happiness gradually towards target (lag system)
        Called daily during advance_time
        """
        self.target_happiness = self.calculate_target_happiness()
        
        # Move happiness towards target
        if self.happiness < self.target_happiness:
            self.happiness = min(self.target_happiness, self.happiness + self.happiness_change_rate)
        elif self.happiness > self.target_happiness:
            self.happiness = max(self.target_happiness, self.happiness - self.happiness_change_rate)
        
        # Round to 1 decimal place
        self.happiness = round(self.happiness, 1)
    
    def calculate_population_growth_rate(self) -> float:
        """Calculate weekly population growth rate percentage"""
        if len(self.population_growth_history) < 2:
            return 0.0
        
        # Average growth over last 4 weeks
        recent_growth = self.population_growth_history[-4:]
        if not recent_growth:
            return 0.0
        
        avg_growth = sum(recent_growth) / len(recent_growth)
        base_population = max(1, self.population - sum(recent_growth))
        
        return (avg_growth / base_population) * 100
    
    def calculate_raid_chance(self) -> float:
        """Calculate chance of bandit raid (0-100%)"""
        protection = self.calculate_protection()
        
        # Base raid chance decreases with protection
        # At 0 protection = 8% chance, at 100 protection = 0.5% chance
        base_chance = max(0.5, 8 - (protection * 0.075))
        
        return min(8, base_chance)
    
    def execute_bandit_raid(self) -> dict:
        """Execute a bandit raid and return results"""
        raid_chance = self.calculate_raid_chance()
        
        if random.random() * 100 > raid_chance:
            return {'success': False, 'message': 'No raid occurred'}
        
        # Raid succeeds!
        results = {
            'success': True,
            'gold_stolen': 0,
            'buildings_destroyed': [],
            'casualties': 0
        }
        
        # Steal 30-40% of gold
        gold_stolen_percent = random.uniform(0.30, 0.40)
        gold_stolen = int(self.gold * gold_stolen_percent)
        self.gold = max(0, self.gold - gold_stolen)
        results['gold_stolen'] = gold_stolen
        
        # Destroy 1-3 random buildings
        destructible_buildings = []
        for building_type, count in self.buildings.items():
            if count > 0 and building_type not in ['stone_walls', 'castle_keep', 'stone_fort']:
                for _ in range(count):
                    destructible_buildings.append(building_type)
        
        if destructible_buildings:
            num_to_destroy = min(random.randint(1, 3), len(destructible_buildings))
            destroyed = random.sample(destructible_buildings, num_to_destroy)
            
            for building_type in destroyed:
                self.buildings[building_type] -= 1
                building_name = Building.BUILDING_TYPES[building_type]['name']
                results['buildings_destroyed'].append(building_name)
                
                # Remove plant days if it's a field
                if building_type == 'wheat_field' and self.wheat_field_plant_days:
                    self.wheat_field_plant_days.pop()
                elif building_type == 'vegetable_garden' and self.vegetable_garden_plant_days:
                    self.vegetable_garden_plant_days.pop()
                elif building_type == 'orchard' and self.orchard_plant_days:
                    self.orchard_plant_days.pop()
                elif building_type == 'vineyard' and self.vineyard_plant_days:
                    self.vineyard_plant_days.pop()
        
        # Population casualties (5-15% of population)
        casualty_percent = random.uniform(0.05, 0.15)
        casualties = int(self.population * casualty_percent)
        self.population = max(20, self.population - casualties)  # Minimum 20 people
        results['casualties'] = casualties
        
        return results
    
    def withdraw_resources(self, gold: float = 0, beer: int = 0, wine: int = 0, grain: int = 0, tools: int = 0) -> bool:
        """Withdraw resources from the holdfast"""
        # Check if we have enough resources
        if (gold > self.gold or beer > self.beer or wine > self.wine or 
            grain > self.grain or tools > self.tools):
            return False
        
        # Withdraw resources
        self.gold -= gold
        self.beer -= beer
        self.wine -= wine
        self.grain -= grain
        self.tools -= tools
        
        return True

    def calculate_daily_gold_production(self) -> float:
        """Calculate total daily gold production (before upkeep)"""
        # Base gold increases with population (1g per 10 people)
        gold = self.base_gold_per_day + (self.population / 10)
        
        # Convert silver to gold (10 silver = 1 gold)
        daily_silver = 0
        
        # Calculate silver from all buildings
        for building_type, count in self.buildings.items():
            building_info = Building.BUILDING_TYPES.get(building_type, {})
            if 'daily_silver' in building_info:
                daily_silver += building_info['daily_silver'] * count
        
        # Apply market bonuses - each market increases silver by 10%
        market_count = self.buildings.get('market', 0)
        if market_count > 0:
            market_bonus = 1 + (0.1 * market_count)
            daily_silver *= market_bonus
        
        # Apply canal major bonus - 15% boost to all silver
        if self.buildings.get('canal_major', 0) > 0:
            canal_bonus = 1.15
            daily_silver *= canal_bonus
        
        gold += daily_silver / 10
        
        return gold
    
    def calculate_daily_upkeep(self) -> float:
        """Calculate total daily upkeep costs"""
        upkeep_silver = 0
        
        # Calculate upkeep from all buildings
        for building_type, count in self.buildings.items():
            building_info = Building.BUILDING_TYPES.get(building_type, {})
            if 'daily_upkeep' in building_info:
                upkeep_silver += building_info['daily_upkeep'] * count
        
        # Convert to gold (10 silver = 1 gold)
        return upkeep_silver / 10

    def advance_time(self, days: int):
        """Advance time and process production"""
        print(f"\n=== Advancing {days} day(s) ===")
        
        for day in range(days):
            self.days_elapsed += 1
            
            # Daily gold production and upkeep
            daily_income = self.calculate_daily_gold_production()
            daily_upkeep = self.calculate_daily_upkeep()
            net_gold = daily_income - daily_upkeep
            self.gold += net_gold
            
            # Update happiness gradually (lag system)
            self.update_happiness()
            
            # Daily raid check
            raid_results = self.execute_bandit_raid()
            if raid_results['success']:
                print(f"\n🚨 BANDIT RAID on day {self.days_elapsed}! 🚨")
                print(f"  Bandits stole {raid_results['gold_stolen']:.1f} gold!")
                if raid_results['buildings_destroyed']:
                    print(f"  Buildings destroyed: {', '.join(raid_results['buildings_destroyed'])}")
                if raid_results['casualties'] > 0:
                    print(f"  Population casualties: {raid_results['casualties']} people")
                print("  Increase protection to reduce future raid risk!")
            
            # Population growth (every 7 days based on happiness)
            if self.days_elapsed % 7 == 0:
                self._check_population_growth()
            
            # Check for periodic production
            self._check_production()
            
            if (day + 1) % 10 == 0 or day == days - 1:
                upkeep_breakdown = f" (Income: {daily_income:.1f}g, Upkeep: -{daily_upkeep:.1f}g)" if daily_upkeep > 0 else ""
                print(f"Day {self.days_elapsed}: Net {net_gold:+.1f}g{upkeep_breakdown} → Total: {self.gold:.1f}g")
    
    def _check_population_growth(self):
        """Check for population growth based on happiness"""
        happiness = self.happiness  # Use current happiness (with lag)
        
        # Population only grows if happiness is 65 or higher
        if happiness < 65:
            weekly_growth = 0
        else:
            # Growth chance based on happiness above 65
            # At 65 happiness = 10% chance, at 100 = 45% chance
            growth_chance = (happiness - 65) / 100 + 0.10
            
            # Growth bonus from special buildings
            growth_bonus = 0
            growth_bonus += self.buildings.get('church', 0) * 2
            growth_bonus += self.buildings.get('hospital', 0) * 3
            growth_bonus += self.buildings.get('aqueduct', 0) * 2
            
            # Random population growth
            weekly_growth = 0
            if random.random() < growth_chance:
                weekly_growth = random.randint(1, 3) + growth_bonus
                self.population += weekly_growth
                print(f"  Population grew by {weekly_growth}! New population: {self.population} (Happiness: {happiness:.1f})")
        
        # Track growth history (keep last 8 weeks)
        self.population_growth_history.append(weekly_growth)
        if len(self.population_growth_history) > 8:
            self.population_growth_history.pop(0)

    def _check_production(self):
        """Check and process periodic production (alchemy, mining, brewing, harvesting)"""
        
        # Alchemy gardens (every 10 days)
        if self.days_elapsed % 10 == 0 and self.buildings['alchemy_garden'] > 0:
            for _ in range(self.buildings['alchemy_garden']):
                amount = self._roll_dice('1d8+1')
                print(f"  Alchemy Garden produced {amount} alchemy supplies")
        
        # Mines (every 10 days)
        if self.days_elapsed % 10 == 0 and self.buildings['mine'] > 0:
            for _ in range(self.buildings['mine']):
                amount = self._roll_dice('1d8+1')
                print(f"  Mine produced {amount} foraging ingredients")
        
        # Taverns (every 7 days)
        if self.days_elapsed % 7 == 0 and self.buildings['tavern'] > 0:
            beer_produced = self.buildings['tavern'] * 5
            self.beer += beer_produced
            print(f"  Taverns produced {beer_produced} beer (Total: {self.beer})")
        
        # Blacksmiths (every 14 days)
        if self.days_elapsed % 14 == 0 and self.buildings['blacksmith'] > 0:
            tools_produced = self.buildings['blacksmith'] * 2
            self.tools += tools_produced
            print(f"  Blacksmiths produced {tools_produced} tools (Total: {self.tools})")
        
        # Vineyards (every 7 days for wine)
        if self.days_elapsed % 7 == 0 and self.buildings['vineyard'] > 0:
            wine_produced = self.buildings['vineyard'] * 3
            self.wine += wine_produced
            print(f"  Vineyards produced {wine_produced} wine (Total: {self.wine})")
        
        # Festival Ground (every 30 days)
        if self.days_elapsed % 30 == 0 and self.buildings.get('festival_ground', 0) > 0:
            building_info = Building.BUILDING_TYPES['festival_ground']
            festival_gold = building_info.get('monthly_gold', 80)
            self.gold += festival_gold
            print(f"  Festival Ground hosted celebration! +{festival_gold}g")
        
        # Wheat fields (harvest after 60 days)
        self._check_harvests('wheat_field', 60, 200, 'grain', self.wheat_field_plant_days)
        
        # Vegetable gardens (harvest after 30 days)
        self._check_harvests('vegetable_garden', 30, 80, 'vegetables', self.vegetable_garden_plant_days)
        
        # Orchards (harvest after 120 days)
        self._check_harvests('orchard', 120, 400, 'fruit', self.orchard_plant_days)
        
        # Vineyards (harvest after 90 days)
        self._check_harvests('vineyard', 90, 350, 'grapes', self.vineyard_plant_days)
    
    def _check_harvests(self, field_type: str, harvest_days: int, harvest_gold: int, crop_name: str, plant_days_list: list):
        """Check and process harvests for a specific field type"""
        fields_to_harvest = []
        for i, plant_day in enumerate(plant_days_list):
            if self.days_elapsed - plant_day >= harvest_days:
                fields_to_harvest.append(i)
        
        for i in reversed(fields_to_harvest):
            self.gold += harvest_gold
            if crop_name == 'grain':
                self.grain += 1
            plant_day = plant_days_list.pop(i)
            print(f"  {field_type.replace('_', ' ').title()} harvested! +{harvest_gold}g, +1 {crop_name} (planted on day {plant_day})")
    
    def _roll_dice(self, dice_str: str) -> int:
        """Roll dice in format '1d8+1'"""
        if 'd' not in dice_str:
            return int(dice_str)
        
        parts = dice_str.split('+')
        dice_part = parts[0]
        modifier = int(parts[1]) if len(parts) > 1 else 0
        
        num_dice, die_size = map(int, dice_part.split('d'))
        total = sum(random.randint(1, die_size) for _ in range(num_dice))
        
        return total + modifier
    
    def build(self, building_type: str) -> bool:
        """Attempt to build a new building"""
        if building_type not in self.buildings:
            print(f"Unknown building type: {building_type}")
            return False
        
        info = Building.BUILDING_TYPES[building_type]
        current_count = self.buildings[building_type]
        
        # Check population requirement
        min_pop = info.get('min_population', 0)
        if self.population < min_pop:
            print(f"{info['name']} requires at least {min_pop} population (current: {self.population})")
            return False
        
        # Check building requirements
        requires = info.get('requires')
        if requires:
            if requires == 'chapel' and self.buildings['chapel'] == 0:
                print(f"{info['name']} requires a Chapel first")
                return False
            elif requires == 'wood_fort' and self.castle_type != 'wood_fort':
                print(f"{info['name']} can only be built on a wood fort")
                return False
            elif requires == 'stone_fort' and self.castle_type != 'stone_fort':
                print(f"{info['name']} requires stone fort first")
                return False
        
        # Check max count (dynamic based on population)
        max_allowed = Building.get_max_count(building_type, self.population)
        if max_allowed != 999 and current_count >= max_allowed:
            print(f"Maximum {info['name']}s reached ({max_allowed})")
            if max_allowed > info.get('max_count', 0):
                print(f"  (Base limit: {info.get('max_count')}, bonus from population)")
            return False
        
        # Calculate cost with carpenter discount
        base_cost = Building.get_cost(building_type, current_count)
        discount = self.buildings['carpenter'] * 0.1  # 10% per carpenter shop
        cost = int(base_cost * (1 - discount))
        
        if self.gold < cost:
            shortfall = cost - self.gold
            days_needed = shortfall / max(1, self.calculate_daily_gold_production() - self.calculate_daily_upkeep())
            print(f"💰 INSUFFICIENT FUNDS")
            print(f"   Need: {cost}g")
            print(f"   Have: {self.gold:.1f}g")
            print(f"   Shortfall: {shortfall:.1f}g")
            print(f"   💡 Advance ~{days_needed:.0f} days to earn enough gold")
            return False
        
        # Build it
        self.gold -= cost
        self.buildings[building_type] += 1
        
        # Handle castle upgrades
        if info.get('castle_upgrade'):
            self.castle_type = info['castle_upgrade']
            print(f"Castle upgraded to {self.castle_type.replace('_', ' ').title()}!")
        
        # Special handling for different field types
        if building_type == 'wheat_field':
            self.wheat_field_plant_days.append(self.days_elapsed)
        elif building_type == 'vegetable_garden':
            self.vegetable_garden_plant_days.append(self.days_elapsed)
        elif building_type == 'orchard':
            self.orchard_plant_days.append(self.days_elapsed)
        elif building_type == 'vineyard':
            self.vineyard_plant_days.append(self.days_elapsed)
        
        discount_text = f" (discounted from {base_cost}g)" if discount > 0 else ""
        
        # Show detailed construction message
        print(f"\n🏗️  CONSTRUCTION COMPLETE: {info['name']} 🏗️")
        print(f"   💰 Cost: {cost}g{discount_text}")
        print(f"   📊 Count: {self.buildings[building_type]} (Max: {Building.get_max_count(building_type, self.population)})")
        
        # Show building stats
        stats = []
        if 'daily_silver' in info:
            stats.append(f"+{info['daily_silver']}s/day income")
        if 'daily_upkeep' in info:
            stats.append(f"-{info['daily_upkeep']}s/day upkeep")
        if 'happiness' in info and info['happiness'] != 0:
            stats.append(f"{info['happiness']:+d} happiness")
        if 'protection_bonus' in info:
            stats.append(f"+{info['protection_bonus']} protection")
        if 'harvest_gold' in info:
            stats.append(f"{info['harvest_gold']}g harvest after {info['harvest_days']} days")
        if 'production_amount' in info:
            stats.append(f"+{info['production_amount']} {info.get('production_item', 'items')} every {info['production_days']} days")
        if 'building_discount' in info:
            stats.append(f"{info['building_discount']*100:.0f}% building discount")
        if 'silver_multiplier' in info:
            stats.append(f"{(info['silver_multiplier']-1)*100:.0f}% silver production bonus")
        
        if stats:
            print(f"   📈 Effects: {', '.join(stats)}")
        
        print(f"   💡 {info['description']}")
        return True
    
    def get_status(self) -> str:
        """Get formatted status report"""
        daily_income = self.calculate_daily_gold_production()
        daily_upkeep = self.calculate_daily_upkeep()
        net_gold = daily_income - daily_upkeep
        protection = self.calculate_protection()
        target_happiness = self.calculate_target_happiness()
        growth_rate = self.calculate_population_growth_rate()
        raid_chance = self.calculate_raid_chance()
        
        status = f"""
╔══════════════════════════════════════════════════════╗
║  {self.holdfast_name.upper()} - {self.group_name}
╚══════════════════════════════════════════════════════╝

📅 Time Elapsed: {self.days_elapsed} days ({self.days_elapsed // 7} weeks, {self.days_elapsed % 7} days)
🏰 Castle Type: {self.castle_type.replace('_', ' ').title()}
👥 Population: {self.population} (Growth: {growth_rate:.1f}%/week)
😊 Happiness: {self.happiness:.1f}/100 (Target: {target_happiness}/100)
🛡️ Protection: {protection:.1f} (Raid Chance: {raid_chance:.1f}%)

💰 RESOURCES
   Gold: {self.gold:.1f}g
   Silver: {self.silver}s
   Beer: {self.beer}
   Wine: {self.wine}
   Grain: {self.grain}
   Tools: {self.tools}

📊 PRODUCTION
   Daily Income: {daily_income:.1f}g
   Daily Upkeep: -{daily_upkeep:.1f}g
   Net Daily Gold: {net_gold:.1f}g/day

🏗️ BUILDINGS"""
        
        # Group buildings by category
        categories = {
            'Basic': ['alchemy_garden', 'mine', 'tavern', 'guard_tower'],
            'Agriculture': ['wheat_field', 'vegetable_garden', 'orchard', 'vineyard'],
            'Religious': ['chapel', 'church', 'festival_ground'],
            'Crafting': ['blacksmith', 'market', 'carpenter'],
            'Fortification': ['stone_walls', 'castle_keep'],
            'Advanced': ['library', 'hospital', 'lighthouse', 'grand_theater', 'university', 'mint'],
            'Infrastructure': ['aqueduct', 'canal_small', 'canal_major', 'harbor'],
            'Luxury': ['palace', 'colosseum', 'museum']
        }
        
        for category, building_types in categories.items():
            category_buildings = []
            for building_type in building_types:
                count = self.buildings.get(building_type, 0)
                if count > 0:
                    info = Building.BUILDING_TYPES.get(building_type)
                    if info:
                        max_count = Building.get_max_count(building_type, self.population)
                        max_info = f"/{max_count}" if max_count != 999 else ""
                        category_buildings.append(f"{info['name']}: {count}{max_info}")
            
            if category_buildings:
                status += f"\n   {category}: {', '.join(category_buildings)}"
        
        # Show growing crops status
        if self.wheat_field_plant_days or self.vegetable_garden_plant_days or self.orchard_plant_days or self.vineyard_plant_days:
            status += "\n\n🌾 GROWING CROPS"
            
            for field_name, plant_days, harvest_time in [
                ('Wheat Fields', self.wheat_field_plant_days, 60),
                ('Vegetable Gardens', self.vegetable_garden_plant_days, 30),
                ('Orchards', self.orchard_plant_days, 120),
                ('Vineyards', self.vineyard_plant_days, 90)
            ]:
                if plant_days:
                    status += f"\n   {field_name}:\n"
                    for i, plant_day in enumerate(plant_days):
                        days_grown = self.days_elapsed - plant_day
                        days_remaining = harvest_time - days_grown
                        progress = min(100, (days_grown / harvest_time) * 100)
                        status += f"     Field {i+1}: {days_grown}/{harvest_time} days ({progress:.0f}% ready)\n"
        
        return status
    
    def get_building_menu(self) -> str:
        """Get building menu with costs and availability"""
        menu = f"\n🏗️ AVAILABLE BUILDINGS (Population: {self.population}, Happiness: {self.happiness:.1f}/100)\n"
        
        # Group buildings by category and availability
        available = []
        locked = []
        maxed = []
        
        for building_type, info in Building.BUILDING_TYPES.items():
            current = self.buildings[building_type]
            min_pop = info.get('min_population', 0)
            max_count = Building.get_max_count(building_type, self.population)
            requires = info.get('requires')
            
            # Check if locked
            is_locked = False
            lock_reason = ""
            
            if self.population < min_pop:
                is_locked = True
                lock_reason = f"Requires {min_pop} population"
            elif requires and not self._check_requirement(requires):
                is_locked = True
                lock_reason = f"Requires {requires.replace('_', ' ')}"
            elif max_count != 999 and current >= max_count:
                maxed.append((building_type, info, current, max_count))
                continue
            
            if is_locked:
                locked.append((building_type, info, lock_reason))
            else:
                available.append((building_type, info, current))
        
        # Show available buildings
        if available:
            menu += "\n📝 AVAILABLE TO BUILD:\n"
            for building_type, info, current in available:
                cost = Building.get_cost(building_type, current)
                # Apply carpenter discount
                discount = self.buildings.get('carpenter', 0) * 0.1
                actual_cost = int(cost * (1 - discount))
                
                discount_text = f" (discounted from {cost}g)" if discount > 0 else ""
                
                # Build detailed stats
                stats = []
                if 'daily_silver' in info:
                    stats.append(f"+{info['daily_silver']}s/day")
                if 'daily_upkeep' in info:
                    stats.append(f"-{info['daily_upkeep']}s/day upkeep")
                if 'happiness' in info and info['happiness'] != 0:
                    stats.append(f"{info['happiness']:+d} happiness")
                if 'protection_bonus' in info:
                    stats.append(f"+{info['protection_bonus']} protection")
                if 'harvest_gold' in info:
                    stats.append(f"{info['harvest_gold']}g harvest/{info['harvest_days']}days")
                if 'production_amount' in info:
                    stats.append(f"+{info['production_amount']} {info.get('production_item', 'items')}/{info['production_days']}days")
                
                max_count = Building.get_max_count(building_type, self.population)
                max_info = f"/{max_count}" if max_count != 999 else ""
                
                menu += f"\n{building_type}: {info['name']} ({current}{max_info})\n"
                menu += f"  💰 Cost: {actual_cost}g{discount_text}\n"
                if stats:
                    menu += f"  📊 Stats: {', '.join(stats)}\n"
                menu += f"  📝 {info['description']}\n"
        
        # Show locked buildings
        if locked:
            menu += "\n🔒 LOCKED (Requirements not met):\n"
            for building_type, info, reason in locked:
                menu += f"\n{building_type}: {info['name']} - {reason}\n"
                menu += f"  {info['description']}\n"
        
        # Show maxed buildings
        if maxed:
            menu += "\n✅ MAXED OUT:\n"
            for building_type, info, current, max_count in maxed:
                menu += f"\n{info['name']}: {current}/{max_count}\n"
        
        return menu
    
    def _check_requirement(self, requirement: str) -> bool:
        """Check if a building requirement is met"""
        if requirement == 'chapel':
            return self.buildings['chapel'] > 0
        elif requirement == 'wood_fort':
            return self.castle_type == 'wood_fort'
        elif requirement == 'stone_fort':
            return self.castle_type == 'stone_fort'
        return True