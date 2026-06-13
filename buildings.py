"""
Building definitions and configuration for the D&D Holdfast Management System
"""

class Building:
    """Base class for holdfast buildings"""
    
    BUILDING_TYPES = {
        # TIER 1: Early Game (0-40 pop)
        'alchemy_garden': {
            'name': 'Alchemy Garden',
            'base_cost': 80,
            'cost_increase': 20,
            'max_count': 2,  # Increases to 4 at 100 pop
            'daily_silver': 8,  # Reduced from 15
            'daily_upkeep': 8,  # Increased from 2
            'production_days': 10,
            'production_dice': '1d6',  # Reduced from 1d8+1
            'description': 'Produces alchemy supplies and modest silver',
            'happiness': 1,
            'min_population': 0
        },
        'mine': {
            'name': 'Mine',
            'base_cost': 120,
            'cost_increase': 30,
            'max_count': 2,  # Increases to 3 at 150 pop
            'daily_silver': 12,  # Reduced from 26
            'daily_upkeep': 12,  # Increased from 5
            'production_days': 10,
            'production_dice': '1d6',
            'description': 'Produces foraging ingredients and silver',
            'happiness': -5,  # Mining is dirty work
            'min_population': 0
        },
        'tavern': {
            'name': 'Tavern',
            'base_cost': 60,
            'cost_increase': 30,
            'max_count': 3,  # Increases to 5 at 100 pop
            'daily_silver': 10,  # Reduced from 20
            'daily_upkeep': 10,  # Increased from 4
            'production_days': 7,
            'production_amount': 3,  # Reduced from 5
            'production_item': 'beer',
            'description': 'Produces beer and increases happiness',
            'happiness': 5,
            'min_population': 0
        },
        'guard_tower': {
            'name': 'Guard Tower',
            'base_cost': 25,
            'cost_increase': 15,
            'max_count': None,
            'daily_upkeep': 17,  # Increased from 8
            'protection_bonus': 10,
            'description': 'Increases protection, requires daily wages',
            'happiness': 0,
            'min_population': 0
        },
        'wheat_field': {
            'name': 'Wheat Field',
            'base_cost': 50,
            'cost_increase': 15,
            'max_count': None,
            'daily_silver': 0,  # Reduced from 19
            'daily_upkeep': 12,  # Increased from 3
            'harvest_days': 60,
            'harvest_gold': 120,  # Reduced from 200
            'description': 'Produces grain and gold on harvest',
            'happiness': 0,
            'min_population': 0
        },
        
        # TIER 2: Growing Settlement (40-80 pop)
        'vegetable_garden': {
            'name': 'Vegetable Garden',
            'base_cost': 45,
            'cost_increase': 15,
            'max_count': 3,  # Increases to 6 at 120 pop
            'daily_silver': 0,  # Reduced from 8
            'daily_upkeep': 8,  # Increased from 2
            'harvest_days': 30,
            'harvest_gold': 50,  # Reduced from 80
            'description': 'Faster growing crops, less profit per harvest',
            'happiness': 1,
            'min_population': 30
        },
        'orchard': {
            'name': 'Orchard',
            'base_cost': 150,
            'cost_increase': 40,
            'max_count': 2,  # Increases to 4 at 150 pop
            'daily_silver': 0,  # Reduced from 5
            'daily_upkeep': 10,  # Increased from 4
            'harvest_days': 120,
            'harvest_gold': 280,  # Reduced from 400
            'description': 'Long-term investment, high yield fruit trees',
            'happiness': 2,
            'min_population': 50
        },
        'vineyard': {
            'name': 'Vineyard',
            'base_cost': 180,
            'cost_increase': 50,
            'max_count': 2,  # Increases to 3 at 120 pop
            'daily_silver': 0,  # Reduced from 12
            'daily_upkeep': 12,  # Increased from 5
            'harvest_days': 90,
            'harvest_gold': 220,  # Reduced from 350
            'production_item': 'wine',
            'production_amount': 2,  # Reduced from 3
            'description': 'Produces fine wine, increases happiness significantly',
            'happiness': 4,
            'min_population': 60
        },
        'blacksmith': {
            'name': 'Blacksmith',
            'base_cost': 140,
            'cost_increase': 50,
            'max_count': 2,  # Increases to 4 at 150 pop
            'daily_silver': 15,  # Reduced from 30
            'daily_upkeep': 14,  # Increased from 8
            'production_days': 14,
            'production_item': 'tools',
            'production_amount': 2,
            'description': 'Crafts tools and weapons, provides defense bonus',
            'happiness': 1,
            'protection_bonus': 5,
            'min_population': 35
        },
        'carpenter': {
            'name': 'Carpenter Shop',
            'base_cost': 110,
            'cost_increase': 40,
            'max_count': 2,
            'daily_silver': 12,  # Reduced from 25
            'daily_upkeep': 12,  # Increased from 6
            'description': 'Reduces building costs by 10%',
            'happiness': 0,
            'building_discount': 0.1,
            'min_population': 30
        },
        
        # TIER 3: Established Town (80-120 pop)
        'chapel': {
            'name': 'Chapel',
            'base_cost': 250,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 21,  # Increased from 15
            'description': 'Provides spiritual guidance, major happiness boost',
            'happiness': 15,
            'min_population': 40
        },
        'market': {
            'name': 'Market',
            'base_cost': 320,
            'cost_increase': 150,
            'max_count': 2,  # Increases to 3 at 180 pop
            'daily_silver': 20,  # Reduced from 40
            'daily_upkeep': 18,  # Increased from 12
            'description': 'Trading hub, increases all building silver production by 10%',
            'happiness': 8,
            'silver_multiplier': 1.1,
            'min_population': 60
        },
        'festival_ground': {
            'name': 'Festival Ground',
            'base_cost': 220,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 14,  # Increased from 8
            'production_days': 30,
            'description': 'Monthly festivals boost happiness and attract visitors',
            'happiness': 10,
            'monthly_gold': 80,  # Reduced from 150
            'min_population': 70
        },
        'library': {
            'name': 'Library',
            'base_cost': 380,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 26,  # Increased from 20
            'description': 'Repository of knowledge, enables advanced research',
            'happiness': 8,
            'research_bonus': 1,
            'min_population': 75
        },
        'hospital': {
            'name': 'Hospital',
            'base_cost': 480,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 31,  # Increased from 25
            'description': 'Heals the sick, major population growth bonus',
            'happiness': 12,
            'population_growth_bonus': 3,
            'min_population': 90
        },
        'lighthouse': {
            'name': 'Lighthouse',
            'base_cost': 420,
            'cost_increase': 0,
            'max_count': 1,
            'daily_silver': 25,  # Reduced from 45
            'daily_upkeep': 16,  # Increased from 10
            'description': 'Guides trade ships, steady silver income',
            'happiness': 6,
            'min_population': 80
        },
        
        # TIER 4: Fortifications (100-150 pop)
        'stone_walls': {
            'name': 'Stone Walls',
            'base_cost': 1000,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 21,  # Increased from 15
            'description': 'Upgrade from wood fort, major protection boost',
            'happiness': -2,  # Walls are necessary but not loved
            'protection_bonus': 30,
            'castle_upgrade': 'stone_fort',
            'min_population': 80,
            'requires': 'wood_fort'
        },
        'castle_keep': {
            'name': 'Castle Keep',
            'base_cost': 1800,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 36,  # Increased from 30
            'description': 'Ultimate fortification, massive protection and prestige',
            'happiness': -4,  # Keeps are imposing and costly
            'protection_bonus': 50,
            'castle_upgrade': 'stone_castle',
            'min_population': 150,
            'requires': 'stone_fort'
        },
        
        # TIER 5: Advanced City (120+ pop)
        'church': {
            'name': 'Church',
            'base_cost': 650,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 41,  # Increased from 35
            'description': 'Grand place of worship, massive happiness and population growth',
            'happiness': 30,
            'population_growth_bonus': 2,
            'min_population': 100,
            'requires': 'chapel'
        },
        'grand_theater': {
            'name': 'Grand Theater',
            'base_cost': 550,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 24,  # Increased from 18
            'daily_silver': 30,
            'description': 'Entertainment for the masses, significant happiness boost',
            'happiness': 12,
            'min_population': 110
        },
        'university': {
            'name': 'University',
            'base_cost': 800,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 46,  # Increased from 40
            'description': 'Advanced learning center, major happiness and research',
            'happiness': 15,
            'research_bonus': 2,
            'min_population': 130,
            'requires': 'library'
        },
        'mint': {
            'name': 'Mint',
            'base_cost': 900,
            'cost_increase': 0,
            'max_count': 1,
            'daily_silver': 40,
            'daily_upkeep': 31,  # Increased from 25
            'description': 'Coins your own currency, substantial silver income',
            'happiness': -2,  # Minting is noisy and disruptive
            'min_population': 140
        },
        
        # TIER 6: Infrastructure Megaprojects (150+ pop)
        'aqueduct': {
            'name': 'Aqueduct',
            'base_cost': 1200,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 26,  # Increased from 20
            'description': 'Fresh water supply, enables canal and boosts happiness',
            'happiness': 18,
            'population_growth_bonus': 2,
            'min_population': 150
        },
        'canal_small': {
            'name': 'Small Canal',
            'base_cost': 800,
            'cost_increase': 200,
            'max_count': 2,  # Can build up to 2 small canals
            'daily_silver': 10,
            'daily_upkeep': 21,  # Increased from 15
            'description': 'Local waterway for trade, good silver income',
            'happiness': 8,
            'min_population': 160,
            'requires': 'aqueduct'
        },
        'canal_major': {
            'name': 'Major Canal',
            'base_cost': 2500,
            'cost_increase': 0,
            'max_count': 1,
            'daily_silver': 40,
            'daily_upkeep': 46,  # Increased from 40
            'description': 'Grand canal connecting to Dredge Lake, massive trade boost',
            'happiness': 25,
            'silver_multiplier': 1.15,  # 15% bonus to all silver production
            'min_population': 200,
            'requires': 'canal_small'
        },
        'harbor': {
            'name': 'Harbor',
            'base_cost': 1400,
            'cost_increase': 0,
            'max_count': 1,
            'daily_silver': 100,
            'daily_upkeep': 36,  # Increased from 30
            'description': 'Seaport for international trade',
            'happiness': 15,
            'min_population': 170
        },
        
        # TIER 7: Luxury & Endgame (180+ pop)
        'palace': {
            'name': 'Palace',
            'base_cost': 3000,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 66,  # Increased from 60
            'description': 'Symbol of power and prosperity, enormous happiness',
            'happiness': 35,
            'min_population': 200
        },
        'colosseum': {
            'name': 'Colosseum',
            'base_cost': 2200,
            'cost_increase': 0,
            'max_count': 1,
            'daily_silver': 50,
            'daily_upkeep': 41,  # Increased from 35
            'description': 'Grand arena for games and spectacles',
            'happiness': 20,
            'min_population': 180
        },
        'museum': {
            'name': 'Museum',
            'base_cost': 1600,
            'cost_increase': 0,
            'max_count': 1,
            'daily_upkeep': 31,  # Increased from 25
            'description': 'Preserves history and culture',
            'happiness': 12,
            'min_population': 160
        }
    }
    
    @staticmethod
    def get_cost(building_type: str, current_count: int) -> int:
        """Calculate cost for next building of this type"""
        info = Building.BUILDING_TYPES.get(building_type)
        if not info:
            return 0
        return info['base_cost'] + (info['cost_increase'] * current_count)
    
    @staticmethod
    def get_max_count(building_type: str, population: int) -> int:
        """Get dynamic max count based on population"""
        info = Building.BUILDING_TYPES.get(building_type)
        if not info:
            return 0
        
        base_max = info.get('max_count')
        if base_max is None:
            return 999  # Unlimited
        
        # Increase max counts at population thresholds
        bonus = 0
        if building_type in ['alchemy_garden', 'tavern']:
            if population >= 100:
                bonus = 2
        elif building_type in ['vegetable_garden']:
            if population >= 120:
                bonus = 3
        elif building_type in ['mine', 'orchard', 'blacksmith']:
            if population >= 150:
                bonus = 1 if building_type == 'mine' else 2
        elif building_type in ['vineyard']:
            if population >= 120:
                bonus = 1
        elif building_type == 'market':
            if population >= 180:
                bonus = 1
        
        return base_max + bonus
