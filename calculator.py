"""
Solar Calculator Module
Clean, structured functions for solar potential estimation
"""

import math
from typing import Dict, Any

class SolarCalculator:
    def __init__(self):
        # Roof type multipliers (area adjustment factors)
        self.ROOF_MULTIPLIERS = {
            'gable': 1.5,    # Two sloping sides
            'hip': 1.4,      # Four sloping sides  
            'flat': 1.0,     # Actual area only
            'complex': 1.3   # Default for unknown
        }
        
        # Direction efficiency factors (south-facing = optimal)
        self.DIRECTION_FACTORS = {
            'south': 1.0,
            'southwest': 0.95,
            'southeast': 0.95, 
            'west': 0.85,
            'east': 0.80,
            'north': 0.60
        }
        
        # Pitch efficiency factors (varies by latitude)
        self.PITCH_FACTORS = {
            'flat': 0.85,    # 0-3/12
            'low': 0.95,     # 4-6/12  
            'medium': 1.0,   # 7-9/12 (optimal range)
            'steep': 0.92    # 10/12+
        }
        
        # Shade impact factors
        self.SHADE_FACTORS = {
            'none': 1.0,
            'some': 0.85,
            'heavy': 0.65
        }
        
        # Solar constants
        self.PANEL_EFFICIENCY = 0.20  # 20% efficient panels
        self.SOLAR_HOURS_DAY = 4.5    # Peak sun hours (Texas average)
        self.USABLE_ROOF_RATIO = 0.8  # 80% of roof is usable

    def calculate_roof_area(self, home_sqft: float, stories: int, roof_type: str) -> float:
        """
        Calculate total roof area based on home characteristics
        
        Args:
            home_sqft: Total living area of home
            stories: Number of stories
            roof_type: Roof style (gable, hip, flat, complex)
            
        Returns:
            Estimated roof area in square feet
        """
        try:
            footprint = home_sqft / stories
            multiplier = self.ROOF_MULTIPLIERS.get(roof_type.lower(), 1.3)
            return footprint * multiplier
        except ZeroDivisionError:
            return home_sqft * 1.3  # Fallback

    def calculate_available_solar_area(self, roof_area: float) -> float:
        """
        Calculate area available for solar panels after accounting for setbacks
        """
        return roof_area * self.USABLE_ROOF_RATIO

    def calculate_system_size(self, available_area: float) -> float:
        """
        Calculate solar system size in kW based on available area
        """
        # Typical residential panel: ~18 sqft per panel, ~400W per panel
        panels_count = available_area / 18
        system_kw = (panels_count * 400) / 1000  # Convert to kW
        return round(system_kw, 1)

    def calculate_production_factor(self, direction: str, pitch: str, shade: str, latitude: float = 30.27) -> float:
        """
        Calculate combined production efficiency factor
        
        Args:
            latitude: Default to Austin, TX
        """
        direction_factor = self.DIRECTION_FACTORS.get(direction.lower(), 0.8)
        pitch_factor = self.PITCH_FACTORS.get(pitch.lower(), 1.0)
        shade_factor = self.SHADE_FACTORS.get(shade.lower(), 0.85)
        
        return direction_factor * pitch_factor * shade_factor

    def calculate_annual_production(self, system_kw: float, production_factor: float) -> float:
        """
        Calculate annual energy production in kWh
        """
        daily_production = system_kw * self.SOLAR_HOURS_DAY * production_factor
        annual_production = daily_production * 365
        return round(annual_production)

    def calculate_savings(self, annual_production: float, utility_rate: float = 0.12) -> Dict[str, float]:
        """
        Calculate annual and lifetime savings
        
        Args:
            utility_rate: $/kWh (default Texas average)
        """
        annual_savings = annual_production * utility_rate
        lifetime_savings_25yr = annual_savings * 25
        
        return {
            'annual_savings': round(annual_savings),
            'lifetime_savings': round(lifetime_savings_25yr),
            'monthly_savings': round(annual_savings / 12)
        }

    def estimate_system_cost(self, system_kw: float) -> Dict[str, float]:
        """
        Estimate system cost before incentives
        
        Args:
            system_kw: System size in kW
            
        Returns:
            Dictionary with cost breakdown
        """
        cost_per_watt = 2.50  # National average before incentives
        gross_cost = system_kw * 1000 * cost_per_watt
        
        # Federal tax credit (30%)
        federal_credit = gross_cost * 0.30
        net_cost = gross_cost - federal_credit
        
        return {
            'gross_cost': round(gross_cost),
            'federal_credit': round(federal_credit),
            'net_cost': round(net_cost),
            'cost_per_watt': cost_per_watt
        }

    def calculate_roi(self, net_cost: float, annual_savings: float) -> Dict[str, Any]:
        """
        Calculate return on investment metrics
        """
        if annual_savings <= 0:
            return {'payback_years': 999, 'roi_percentage': 0}
            
        payback_years = net_cost / annual_savings
        roi_percentage = (annual_savings * 25) / net_cost * 100  # 25-year ROI
        
        return {
            'payback_years': round(payback_years, 1),
            'roi_percentage': round(roi_percentage, 1),
            'roi_rating': 'excellent' if roi_percentage > 200 else 'good' if roi_percentage > 100 else 'fair'
        }

    def calculate_solar_estimate(self, user_input: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main function: Calculate complete solar estimate from user input
        
        Expected user_input keys:
            home_sqft: float
            stories: int  
            roof_type: str (gable, hip, flat, complex)
            roof_direction: str (south, southwest, etc.)
            roof_pitch: str (flat, low, medium, steep)
            shade_trees: str (none, some, heavy)
            utility_rate: float (optional)
            latitude: float (optional)
        """
        # Set defaults
        utility_rate = user_input.get('utility_rate', 0.12)
        latitude = user_input.get('latitude', 30.27)  # Default to Austin
        
        # Calculate roof area
        roof_area = self.calculate_roof_area(
            user_input['home_sqft'], 
            user_input['stories'], 
            user_input['roof_type']
        )
        
        # Calculate available solar area
        available_area = self.calculate_available_solar_area(roof_area)
        
        # Calculate system size
        system_kw = self.calculate_system_size(available_area)
        
        # Calculate production factors
        production_factor = self.calculate_production_factor(
            user_input['roof_direction'],
            user_input['roof_pitch'], 
            user_input['shade_trees'],
            latitude
        )
        
        # Calculate energy production
        annual_production = self.calculate_annual_production(system_kw, production_factor)
        
        # Calculate savings
        savings = self.calculate_savings(annual_production, utility_rate)
        
        # Calculate costs
        costs = self.estimate_system_cost(system_kw)
        
        # Calculate ROI
        roi = self.calculate_roi(costs['net_cost'], savings['annual_savings'])
        
        # Return comprehensive results
        return {
            'system_size_kw': system_kw,
            'roof_area_sqft': round(roof_area),
            'available_solar_area_sqft': round(available_area),
            'annual_production_kwh': annual_production,
            'production_factor': round(production_factor, 2),
            'savings': savings,
            'costs': costs,
            'roi': roi,
            'estimated_panels': int(available_area / 18)
        }


# Convenience function for easy usage
def calculate_solar_potential(user_input: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function to calculate solar potential
    """
    calculator = SolarCalculator()
    return calculator.calculate_solar_estimate(user_input)


# Example usage
if __name__ == "__main__":
    # Test with sample data
    sample_input = {
        'home_sqft': 2400,
        'stories': 2,
        'roof_type': 'gable',
        'roof_direction': 'south',
        'roof_pitch': 'medium',
        'shade_trees': 'some',
        'utility_rate': 0.14,  # Higher Texas rate
        'latitude': 30.27  # Austin
    }
    
    result = calculate_solar_potential(sample_input)
    print("Solar Estimate Results:")
    for key, value in result.items():
        print(f"{key}: {value}")