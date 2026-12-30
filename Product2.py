from dataclasses import dataclass

@dataclass
class Product:
    Name: str
    Index: int
    Cost_to_build: list
    num_workers: list
    output_building: list