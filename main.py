import requests
import sys
import json
from time import sleep

# --- IMPORTANT CONFIGURATION ---
# 1. Get a free API key from OpenWeatherMap (https://openweathermap.org/api)
# 2. Replace the empty string below with your actual API key.
API_KEY = "" # Replace with your actual key
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"# -------------------------------

def get_weather_data(city, api_key):
    """Fetches weather data from the OpenWeatherMap API with retries."""
    if not api_key:
        print("Error: API Key is missing. Please update the API_KEY variable in the script.")
        return None

    params = {
        'q': city,
        'units': 'imperial',  # Request temperature in Celsius
        'appid': api_key
    }
    
    max_retries = 3
    
    for attempt in range(max_retries):
        try:
            print(f"Fetching weather for {city} (Attempt {attempt + 1})...")
            # Make the HTTP GET request
            response = requests.get(BASE_URL, params=params, timeout=10)
            response.raise_for_status() # Raises HTTPError for bad responses (4xx or 5xx)

            return response.json()

        except requests.exceptions.HTTPError as e:
            # Handle specific HTTP errors
            if response.status_code == 401:
                print("Error: Invalid API Key. Please check your OpenWeatherMap key.")
                return None
            elif response.status_code == 404:
                print(f"Error: City '{city}' not found.")
                return None
            else:
                print(f"HTTP Error: {e}")
        
        except requests.exceptions.ConnectionError:
            print("Error: Could not connect to the weather service. Check your internet connection.")
        
        except requests.exceptions.Timeout:
            print("Error: The request timed out.")

        except requests.exceptions.RequestException as e:
            # Handle any other request errors (e.g., DNS failure)
            print(f"An unexpected error occurred: {e}")
            
        
        if attempt < max_retries - 1:
            # Exponential backoff for retries
            wait_time = 2 ** attempt
            print(f"Retrying in {wait_time} seconds...")
            sleep(wait_time)

    print("Failed to fetch weather data after multiple retries.")
    return None

def display_weather(data):
    """Formats and prints the weather data to the console."""
    if not data:
        return

    # Extract key information
    city_name = data.get('name')
    country = data.get('sys', {}).get('country')
    
    main_weather = data.get('weather', [{}])[0]
    description = main_weather.get('description', 'N/A').capitalize()

    main_data = data.get('main', {})
    temp = main_data.get('temp')
    feels_like = main_data.get('feels_like')
    humidity = main_data.get('humidity')

    wind_speed = data.get('wind', {}).get('speed') # Wind in m/s

    # --- Print Output ---
    print("\n" + "="*40)
    print(f"☀️ CURRENT WEATHER for {city_name}, {country}")
    print("="*40)
    
    # Temperature and Description
    if temp is not None:
        print(f"Condition: {description}")
        print(f"Temperature: {temp:.1f}°F")
        if feels_like is not None:
            print(f"Feels Like:  {feels_like:.1f}°F")
    
    print("-" * 40)

    # Detailed Metrics
    if humidity is not None:
        print(f"Humidity:    {humidity}%")
    if wind_speed is not None:
        print(f"Wind Speed:  {wind_speed:.1f} mph")
    
    print("="*40)


def main():
    """Main function to run the CLI application."""
    # Check if a city name was provided as a command-line argument
    if len(sys.argv) < 2:
        print("Usage: python weather_cli.py <city_name>")
        print("Example: python weather_cli.py Tokyo")
        sys.exit(1)

    city_name = ' '.join(sys.argv[1:])
    
    # Added line to confirm the city requested by the user
    print(f"Requested city: {city_name}") 
    
    weather_data = get_weather_data(city_name, API_KEY)
    display_weather(weather_data)


if __name__ == "__main__":
    main()