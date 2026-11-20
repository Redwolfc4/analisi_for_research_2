#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Common Schemas & Scientific Status Enums
========================================
Implements strict typing for Three-Dimensional Status Tracking and scientific guardrails.
"""

from enum import Enum


class BaselineMethodEnum(str, Enum):
    B0 = "B0"
    B1 = "B1"
    B2 = "B2"


class ExecutionStatusEnum(str, Enum):
    SUCCESS = "SUCCESS"
    WARNING = "WARNING"
    FAILED = "FAILED"


class EstimateTypeEnum(str, Enum):
    RECIPE_DERIVED_PROXY = "RECIPE_DERIVED_PROXY"
    REFERENCE_BASED_ESTIMATE = "REFERENCE_BASED_ESTIMATE"
    HYPOTHETICAL_STRESS_TEST = "HYPOTHETICAL_STRESS_TEST"


class EmpiricalValidationStatusEnum(str, Enum):
    NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH = "NOT_VALIDATED_AGAINST_PHYSICAL_GROUND_TRUTH"


class ValidityStatusEnum(str, Enum):
    RECIPE_DERIVED_PROXY = "RECIPE_DERIVED_PROXY"
    VERIFIED_COMPARABLE_REFERENCE = "VERIFIED_COMPARABLE_REFERENCE"
    AMBIGUOUS_COMPONENT = "AMBIGUOUS_COMPONENT"
    REFERENCE_UNAVAILABLE = "REFERENCE_UNAVAILABLE"

