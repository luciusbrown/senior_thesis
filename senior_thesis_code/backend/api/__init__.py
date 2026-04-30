
from flask import Blueprint

def create_blueprints():
    from . import districts, classification, voting
    
    return [
        districts.bp,
        classification.bp,
        voting.bp,
    ]

__all__ = ['create_blueprints']
