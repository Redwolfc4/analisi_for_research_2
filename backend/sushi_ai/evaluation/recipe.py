#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Recipe Knowledge Base & Semantic Compatibility Map for Sushi AI.
Maps dish classes to their plausible ingredient/topping constituents,
preventing false spatial associations and informing calorie attribution.
"""

from typing import Dict, Set

# Semantic mapping: Dish Class Name -> Set of Valid Ingredient Class Names
RECIPE_COMPATIBILITY_MAP: Dict[str, Set[str]] = {
    "private_aburi_salmon_nigiri": {"public_salmon"},
    "private_aburi_salmon_nigiri_mayo": {"public_salmon"},
    "private_corn_mayo_gunkan": set(),                      # Sweet corn is not in the 10 public seafood classes
    "private_gunkan_nori": set(),                           # Base shari wrapped in nori sheet
    "private_kani_nigiri": {"public_crab_meat"},
    "private_kani_salad_inari": {"public_fried_tofu_pouch", "public_crab_meat"},
    "private_kappa_maki": set(),                            # Cucumber is not in the 10 public seafood classes
    "private_tamago_kani_uramaki": {"public_tamagoyaki", "public_crab_meat"},
    "private_tamago_maki": {"public_tamagoyaki"},
    "private_tamago_nigiri": {"public_tamagoyaki"},
    "private_tobiko_gunkan": {"public_capelin_roe"}         # Fish roe / capelin roe
}


def is_ingredient_compatible_with_dish(dish_class: str, ingredient_class: str) -> bool:
    """
    Check if a detected ingredient is semantically valid constituent of a detected dish.
    """
    allowed = RECIPE_COMPATIBILITY_MAP.get(dish_class, set())
    return ingredient_class in allowed


def get_expected_ingredients(dish_class: str) -> Set[str]:
    """
    Return set of expected ingredient classes for a given dish.
    """
    return RECIPE_COMPATIBILITY_MAP.get(dish_class, set()).copy()

