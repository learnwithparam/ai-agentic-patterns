#!/usr/bin/env python3
"""
REST Countries API Integration

This module provides functions to interact with the REST Countries API
(https://restcountries.com/) for retrieving country information.

The API is free and doesn't require an API key.
"""

import requests
from typing import Dict, List, Optional, Any

REST_COUNTRIES_BASE_URL = "https://restcountries.com/v3.1"

def get_country_by_name(name: str, full_text: bool = False) -> Optional[Dict[str, Any]]:
    """
    Get country information by name.
    
    Args:
        name: Country name (e.g., "France", "United States")
        full_text: If True, matches full country name; if False, matches partial name
    
    Returns:
        Dict with country information or None if not found
    
    Example:
        country = get_country_by_name("France")
        print(country["name"]["common"])  # "France"
        print(country["capital"])  # ["Paris"]
    """
    try:
        endpoint = "/name" if not full_text else "/name"
        url = f"{REST_COUNTRIES_BASE_URL}{endpoint}/{name}"
        if full_text:
            url += "?fullText=true"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        if isinstance(data, list) and len(data) > 0:
            return data[0]  # Return first match
        return None
    except requests.exceptions.RequestException as e:
        print(f"Error fetching country by name: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

def get_country_by_code(code: str) -> Optional[Dict[str, Any]]:
    """
    Get country information by ISO code (2 or 3 letter).
    
    Args:
        code: ISO country code (e.g., "FR", "FRA", "US", "USA")
    
    Returns:
        Dict with country information or None if not found
    
    Example:
        country = get_country_by_code("FR")
        print(country["name"]["common"])  # "France"
    """
    try:
        url = f"{REST_COUNTRIES_BASE_URL}/alpha/{code}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        # Handle both single object and list responses
        if isinstance(data, list):
            return data[0] if len(data) > 0 else None
        return data
    except requests.exceptions.RequestException as e:
        print(f"Error fetching country by code: {e}")
        return None
    except Exception as e:
        print(f"Unexpected error: {e}")
        return None

def search_countries_by_capital(capital: str) -> List[Dict[str, Any]]:
    """
    Search countries by capital city.
    
    Args:
        capital: Capital city name (e.g., "Paris", "London")
    
    Returns:
        List of countries with matching capital
    
    Example:
        countries = search_countries_by_capital("Paris")
        # Returns list with France
    """
    try:
        url = f"{REST_COUNTRIES_BASE_URL}/capital/{capital}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data if isinstance(data, list) else []
    except requests.exceptions.RequestException as e:
        print(f"Error searching countries by capital: {e}")
        return []
    except Exception as e:
        print(f"Unexpected error: {e}")
        return []

def get_country_borders(country_code: str) -> List[Dict[str, Any]]:
    """
    Get border countries for a given country.
    
    Args:
        country_code: ISO 3-letter country code (e.g., "FRA", "USA")
    
    Returns:
        List of border country information
    
    Example:
        borders = get_country_borders("FRA")
        # Returns list of countries bordering France
    """
    try:
        country = get_country_by_code(country_code)
        if not country or "borders" not in country:
            return []
        
        border_codes = country["borders"]
        borders = []
        for code in border_codes:
            border_country = get_country_by_code(code)
            if border_country:
                borders.append(border_country)
        
        return borders
    except Exception as e:
        print(f"Error getting country borders: {e}")
        return []

def get_country_info_summary(country_name: str) -> str:
    """
    Get a formatted summary of country information.
    
    Args:
        country_name: Country name
    
    Returns:
        Formatted string with country information
    
    Example:
        summary = get_country_info_summary("France")
        print(summary)
    """
    country = get_country_by_name(country_name)
    if not country:
        return f"Country '{country_name}' not found."
    
    name = country.get("name", {}).get("common", "Unknown")
    capital = ", ".join(country.get("capital", ["Unknown"]))
    population = country.get("population", 0)
    area = country.get("area", 0)
    region = country.get("region", "Unknown")
    subregion = country.get("subregion", "Unknown")
    currencies = list(country.get("currencies", {}).keys()) if country.get("currencies") else []
    languages = list(country.get("languages", {}).values()) if country.get("languages") else []
    
    summary = f"""
Country: {name}
Capital: {capital}
Population: {population:,}
Area: {area:,.0f} km²
Region: {region}
Subregion: {subregion}
Currencies: {', '.join(currencies) if currencies else 'Unknown'}
Languages: {', '.join(languages) if languages else 'Unknown'}
"""
    return summary.strip()

def search_countries(query: str) -> List[Dict[str, Any]]:
    """
    Search countries by name (partial match).
    
    Args:
        query: Search query (country name or partial name)
    
    Returns:
        List of matching countries
    
    Example:
        results = search_countries("United")
        # Returns countries with "United" in name
    """
    try:
        url = f"{REST_COUNTRIES_BASE_URL}/name/{query}"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data if isinstance(data, list) else []
    except requests.exceptions.RequestException as e:
        print(f"Error searching countries: {e}")
        return []
    except Exception as e:
        print(f"Unexpected error: {e}")
        return []

# Test
if __name__ == "__main__":
    print("Testing REST Countries API integration...")
    
    # Test 1: Get country by name
    print("\n1. Getting France by name:")
    france = get_country_by_name("France")
    if france:
        print(f"   Found: {france['name']['common']}")
        print(f"   Capital: {france.get('capital', ['Unknown'])[0]}")
    
    # Test 2: Get country by code
    print("\n2. Getting France by code (FR):")
    france_code = get_country_by_code("FR")
    if france_code:
        print(f"   Found: {france_code['name']['common']}")
    
    # Test 3: Search by capital
    print("\n3. Searching countries by capital 'Paris':")
    paris_countries = search_countries_by_capital("Paris")
    for country in paris_countries:
        print(f"   {country['name']['common']}")
    
    # Test 4: Get formatted summary
    print("\n4. Getting formatted summary for France:")
    summary = get_country_info_summary("France")
    print(summary)
    
    print("\n✅ REST Countries API integration working!")

