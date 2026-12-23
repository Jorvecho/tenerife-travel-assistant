"""Significado de los códigos del tiempo que devuelve Open-Meteo."""

from __future__ import annotations

WEATHER_CODES = {
    0: "despejado",
    1: "casi despejado",
    2: "parcialmente nublado",
    3: "nublado",
    45: "niebla",
    48: "niebla con escarcha",
    51: "llovizna débil",
    53: "llovizna",
    55: "llovizna intensa",
    56: "llovizna helada débil",
    57: "llovizna helada intensa",
    61: "lluvia débil",
    63: "lluvia",
    65: "lluvia fuerte",
    66: "lluvia helada débil",
    67: "lluvia helada fuerte",
    71: "nevada débil",
    73: "nevada",
    75: "nevada fuerte",
    77: "granos de nieve",
    80: "chubascos débiles",
    81: "chubascos",
    82: "chubascos fuertes",
    85: "chubascos de nieve débiles",
    86: "chubascos de nieve fuertes",
    95: "tormenta",
    96: "tormenta con granizo débil",
    99: "tormenta con granizo fuerte",
}
