#!/usr/bin/env python3
"""
D&D Holdfast Management System - Main CLI Interface
Manages fiefs for D&D campaigns including buildings, resources, and defense
"""

from manager import HoldfastManager


def main():
    """Main CLI interface"""
    manager = HoldfastManager()
    
    print("""
╔══════════════════════════════════════════════════════╗
║       D&D HOLDFAST MANAGEMENT SYSTEM                 ║
╚══════════════════════════════════════════════════════╝
""")
    
    while True:
        print("\n=== MAIN MENU ===")
        print("1. Select/Create Holdfast")
        print("2. Exit")
        
        choice = input("\nChoice: ").strip()
        
        if choice == '2':
            manager.save_to_csv()
            print("Goodbye!")
            break
        elif choice == '1':
            # Show available groups
            print("\nAvailable Groups:")
            for i, group in enumerate(manager.holdfasts.keys(), 1):
                print(f"{i}. {group}")
            print(f"{len(manager.holdfasts) + 1}. Create New Group")
            
            group_choice = input("\nChoice: ").strip()
            
            if group_choice.isdigit():
                idx = int(group_choice) - 1
                groups = list(manager.holdfasts.keys())
                
                if idx < len(groups):
                    current_holdfast = manager.holdfasts[groups[idx]]
                    manage_holdfast(current_holdfast, manager)
                elif idx == len(groups):
                    group_name = input("Enter group name: ").strip()
                    holdfast_name = input("Enter holdfast name (default: Lockwood): ").strip() or "Lockwood"
                    current_holdfast = manager.create_holdfast(group_name, holdfast_name)
                    manage_holdfast(current_holdfast, manager)


def manage_holdfast(holdfast, manager):
    """Manage a specific holdfast"""
    while True:
        print(holdfast.get_status())
        
        print("\n=== ACTIONS ===")
        print("1. Advance Time")
        print("2. Build")
        print("3. Rename Holdfast")
        print("4. View Building Menu")
        print("5. Treasury Management")
        print("6. Save & Return to Main Menu")
        
        choice = input("\nChoice: ").strip()
        
        if choice == '1':
            days = input("How many days to advance? ").strip()
            if days.isdigit():
                holdfast.advance_time(int(days))
        
        elif choice == '2':
            print(holdfast.get_building_menu())
            building_type = input("\nEnter building type to build (e.g., 'alchemy_garden'): ").strip()
            holdfast.build(building_type)
        
        elif choice == '3':
            new_name = input("Enter new holdfast name: ").strip()
            if new_name:
                holdfast.holdfast_name = new_name
                print(f"Holdfast renamed to {new_name}!")
        
        elif choice == '4':
            print(holdfast.get_building_menu())
            input("\nPress Enter to continue...")
        
        elif choice == '5':
            print(f"\n💰 TREASURY MANAGEMENT 💰")
            print(f"\n📊 Current Resources:")
            print(f"   Gold: {holdfast.gold:.1f}g")
            print(f"   Beer: {holdfast.beer}")
            print(f"   Wine: {holdfast.wine}")
            print(f"   Grain: {holdfast.grain}")
            print(f"   Tools: {holdfast.tools}")
            
            print("\n🏦 Choose Action:")
            print("1. Withdraw Resources")
            print("2. Deposit Gold")
            print("3. Cancel")
            
            action = input("Choice: ").strip()
            
            if action == '1':
                print("\n📤 WITHDRAWAL - How much to withdraw? (Enter 0 to skip)")
                try:
                    gold_w = float(input("Gold: ") or 0)
                    beer_w = int(input("Beer: ") or 0)
                    wine_w = int(input("Wine: ") or 0)
                    grain_w = int(input("Grain: ") or 0)
                    tools_w = int(input("Tools: ") or 0)
                    
                    if holdfast.withdraw_resources(gold_w, beer_w, wine_w, grain_w, tools_w):
                        print(f"\n💼 Withdrew: {gold_w}g, {beer_w} beer, {wine_w} wine, {grain_w} grain, {tools_w} tools")
                        print(f"💰 Remaining Gold: {holdfast.gold:.1f}g")
                    else:
                        print("\n❌ Insufficient resources for withdrawal!")
                except ValueError:
                    print("Invalid input. Please enter numbers only.")
            
            elif action == '2':
                print("\n📥 DEPOSIT GOLD")
                try:
                    gold_deposit = float(input("How much gold to deposit: ") or 0)
                    if gold_deposit > 0:
                        holdfast.gold += gold_deposit
                        print(f"\n💰 Deposited {gold_deposit}g into treasury!")
                        print(f"💰 New Total: {holdfast.gold:.1f}g")
                    else:
                        print("❌ Invalid amount!")
                except ValueError:
                    print("Invalid input. Please enter a number.")
            
            else:
                print("Action cancelled.")
        
        elif choice == '6':
            manager.save_to_csv()
            break


if __name__ == "__main__":
    main()