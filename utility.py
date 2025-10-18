"""
Utility functions for geocoding and utility rate lookup
"""

import requests
import logging
from typing import Dict, Optional, Tuple

# Free geocoding API (Nominatim OpenStreetMap)
GEOCODING_API = "https://nominatim.openstreetmap.org/search"

# Utility rate database (simplified - in production, use a proper API)
UTILITY_RATES = {
    'texas': {
        'austin energy': 0.12,
        'oncor': 0.14,
        'centerpoint': 0.15,
        'aep texas': 0.13,
        'tnmp': 0.14,
        'tnp': 0.14,  # Alternative abbreviation
        'default': 0.14
    },
    'california': {
        'pge': 0.32,
        'sce': 0.28,
        'sdge': 0.40,
        'default': 0.32
    },
    'arizona': {
        'aps': 0.13,
        'srp': 0.12,
        'default': 0.125
    },
    'florida': {
        'fpl': 0.12,
        'duke energy': 0.135,
        'default': 0.13
    },
    'default': 0.15
}

# Major utility companies by state
UTILITY_COMPANIES = {
    'texas': {
        'austin': 'austin energy',
        'houston': 'centerpoint', 
        'dallas': 'oncor',
        'fort worth': 'oncor',
        'san antonio': 'cps energy',
        'el paso': 'el paso electric',
        'default': 'oncor'
    },
    'california': {
        'san francisco': 'pge',
        'los angeles': 'sce', 
        'san diego': 'sdge',
        'default': 'pge'
    },
    'default': 'default'
}

def geocode_address(address: str) -> Optional[Dict]:
    """
    Convert address to latitude/longitude using OpenStreetMap Nominatim
    
    Args:
        address: Full street address
        
    Returns:
        Dictionary with latitude, longitude, and display_name or None if not found
    """
    try:
        headers = {
            'User-Agent': 'SolarCalculatorApp/1.0 (contact@example.com)'
        }
        params = {
            'q': address,
            'format': 'json',
            'limit': 1,
            'countrycodes': 'us',  # Focus on US addresses
            'addressdetails': 1    # Get detailed address components
        }
        
        response = requests.get(GEOCODING_API, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        if data and len(data) > 0:
            location = data[0]
            address_details = location.get('address', {})
            
            return {
                'latitude': float(location['lat']),
                'longitude': float(location['lon']),
                'display_name': location['display_name'],
                'address_details': {
                    'city': address_details.get('city') or address_details.get('town') or address_details.get('village'),
                    'state': address_details.get('state'),
                    'postcode': address_details.get('postcode'),
                    'country': address_details.get('country')
                }
            }
        return None
        
    except requests.exceptions.Timeout:
        logging.error("Geocoding request timed out")
        return None
    except requests.exceptions.RequestException as e:
        logging.error(f"Geocoding request failed: {str(e)}")
        return None
    except Exception as e:
        logging.error(f"Geocoding error: {str(e)}")
        return None

def get_utility_rate(state: str, utility_company: Optional[str] = None) -> float:
    """
    Get average utility rate for a state/utility company
    
    Args:
        state: US state name or abbreviation
        utility_company: Specific utility company name
        
    Returns:
        Electricity rate in $/kWh
    """
    if not state:
        return UTILITY_RATES['default']
    
    # Normalize state name
    state = state.lower()
    if state in ['tx', 'texas']:
        state_key = 'texas'
    elif state in ['ca', 'california']:
        state_key = 'california'
    elif state in ['az', 'arizona']:
        state_key = 'arizona'
    elif state in ['fl', 'florida']:
        state_key = 'florida'
    else:
        state_key = state

    state_rates = UTILITY_RATES.get(state_key, UTILITY_RATES['default'])
    
    if utility_company:
        utility_company = utility_company.lower()
        return state_rates.get(utility_company, state_rates['default'])
    
    return state_rates['default']

def detect_utility_company(state: str, city: Optional[str] = None) -> str:
    """
    Detect utility company based on state and city
    
    Args:
        state: US state name or abbreviation
        city: City name
        
    Returns:
        Detected utility company name
    """
    if not state:
        return 'default'
    
    # Normalize state name
    state = state.lower()
    if state in ['tx', 'texas']:
        state_key = 'texas'
    elif state in ['ca', 'california']:
        state_key = 'california'
    else:
        state_key = 'default'
    
    state_utilities = UTILITY_COMPANIES.get(state_key, UTILITY_COMPANIES['default'])
    
    if city:
        city = city.lower()
        return state_utilities.get(city, state_utilities['default'])
    
    return state_utilities['default']

def extract_location_details(display_name: str, address_details: Dict) -> Tuple[Optional[str], Optional[str]]:
    """
    Extract city and state from geocoding results
    
    Args:
        display_name: Full display name from geocoding
        address_details: Detailed address components
        
    Returns:
        Tuple of (city, state)
    """
    city = address_details.get('city')
    state = address_details.get('state')
    
    # Fallback to parsing display_name if address_details is incomplete
    if not city or not state:
        try:
            parts = [part.strip() for part in display_name.split(',')]
            if len(parts) >= 3:
                if not city:
                    city = parts[0]  # Usually city is first
                if not state:
                    # State is usually 2nd or 3rd from end
                    for part in parts[-3:]:
                        if len(part) == 2 and part.upper() in ['TX', 'CA', 'AZ', 'FL', 'NY', 'IL', 'CO', 'WA']:
                            state = part
                            break
        except Exception as e:
            logging.warning(f"Failed to parse location details: {str(e)}")
    
    return city, state

def validate_address(address: str) -> Tuple[bool, str]:
    """
    Basic address validation
    
    Args:
        address: Address string to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not address or len(address.strip()) < 5:
        return False, "Please enter a valid address"
    
    if len(address.strip()) > 200:
        return False, "Address is too long"
    
    # Basic pattern check (should contain numbers and letters)
    if not any(char.isdigit() for char in address):
        return False, "Address should contain a street number"
    
    return True, ""

# Convenience function for full location lookup
def get_location_data(address: str) -> Dict:
    """
    Get complete location data including coordinates and utility information
    
    Args:
        address: Full street address
        
    Returns:
        Dictionary with location data or error information
    """
    # Validate address first
    is_valid, error_message = validate_address(address)
    if not is_valid:
        return {'error': error_message}
    
    # Geocode address
    location_data = geocode_address(address)
    if not location_data:
        return {'error': 'Address not found. Please try a different address.'}
    
    # Extract location details
    city, state = extract_location_details(
        location_data['display_name'], 
        location_data.get('address_details', {})
    )
    
    # Detect utility company and rate
    utility_company = detect_utility_company(state, city)
    utility_rate = get_utility_rate(state, utility_company)
    
    # Return comprehensive location data
    return {
        'latitude': location_data['latitude'],
        'longitude': location_data['longitude'],
        'display_name': location_data['display_name'],
        'city': city,
        'state': state,
        'utility_company': utility_company.title(),
        'utility_rate': utility_rate,
        'postal_code': location_data.get('address_details', {}).get('postcode')
    }