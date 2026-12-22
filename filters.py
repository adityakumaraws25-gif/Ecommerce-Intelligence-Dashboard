"""Shared, fixed public filter vocabulary."""
from itertools import product

YEARS = ("All", "2016", "2017", "2018")
MONTHS = ("All", "January", "February", "March", "April", "May", "June",
          "July", "August", "September", "October", "November", "December")
STATES = ("All", "AC", "AL", "AM", "AP", "BA", "CE", "DF", "ES", "GO",
          "MA", "MG", "MS", "MT", "PA", "PB", "PE", "PI", "PR", "RJ",
          "RN", "RO", "RR", "RS", "SC", "SE", "SP", "TO")

def scope_key(year, month, state):
    if year not in YEARS or month not in MONTHS or state not in STATES:
        raise ValueError("Invalid filters.")
    return "|".join((year, month, state))

def combinations():
    return product(YEARS, MONTHS, STATES)
