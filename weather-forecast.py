# Authors: Jarrett Clark
# Class: CS 361: Software Engineering 1
# Fle: Weather Forecast Microservice
# Date Created: 30 Nov 2026
# Date Last Modified: 2 Dec 2026

import zmq
import json
import requests

# The National Weather Service API asks for a unique user agent string to identify the app.
USER_AGENT = {
    "User-Agent": "(FiveDayForecastMicroservice, clarkjar@oregonstate.edu)"
}

def start_weather_forecast_service():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:5566")

    while True:
        json_received = socket.recv_string()
        data = json.loads(json_received)
        location = data["location"]
        forecast = get_five_day_forecast(location)
        json_send = json.dumps(forecast)
        socket.send_string(json_send)

# Calculate coordinates from a ZIP code or city and state (e.g., Corvallis, OR)
def get_coordinates(location: str) -> tuple:
    api_url = "https://api.zippopotam.us/us/"

    if location.isdigit():
        api_url = api_url + location
    else:
        city_state = location.split(",")
        city = city_state[0].strip()
        state = city_state[1].strip()
        api_url = api_url + state + "/" + city

    api_response = requests.get(api_url)
    data = api_response.json()   
    first_place = data["places"][0]
    latitude = first_place["latitude"]
    longitude = first_place["longitude"]

    return latitude, longitude

# Get day time humidity, temperature, and cloud conditions for the next 5 days.
def get_five_day_forecast(location: str) -> list:
    latitude, longitude = get_coordinates(location)

    api_url = "https://api.weather.gov/points/" + latitude + "," + longitude
    api_response = requests.get(api_url, headers = USER_AGENT)

    point_data = api_response.json()
    point_properties = point_data["properties"]
    forecast_url = point_properties["forecast"]

    forecast_res = requests.get(forecast_url, headers = USER_AGENT)

    forecast_data = forecast_res.json()
    forecast_properties = forecast_data["properties"]
    forecast_periods = forecast_properties["periods"]

    daytime_periods = []

    for period in forecast_periods:
        # The weather service gives both day and night forecasts. Only use day.
        if period.get("isDaytime"):
            daytime_periods.append(period)

        # The weather service provides more than 5 days of weather forecast.
        if len(daytime_periods) == 5:
            break

    five_day_forecast = []

    for day in daytime_periods:
        temperature = day.get("temperature")
        precipitation = day.get("probabilityOfPrecipitation")
        precipitation_value = precipitation.get("value")
        short_forecast = day.get("shortForecast")

        day_forecast = {
            "temperature": temperature,
            "precipitation": precipitation_value,
            "clouds": short_forecast
        }

        five_day_forecast.append(day_forecast)

    return five_day_forecast

if __name__ == "__main__":
    start_weather_forecast_service()