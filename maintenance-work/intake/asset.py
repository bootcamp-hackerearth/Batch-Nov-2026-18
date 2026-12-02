
class Asset:
    def __init__(self, asset_id, zone, criticality, energy_types, cause_codes):
        self.asset_id = asset_id
        self.zone = zone
        self.criticality = criticality
        self.energy_types = energy_types
        self.cause_codes = cause_codes


# Create an asset
asset1 = Asset(
    "AST001",
    "Zone A",
    "A",
    ["electrical", "mechanical"],
    ["MOTOR_FAILURE", "OVERHEATING"]
)

print("Asset ID:", asset1.asset_id)
print("Zone:", asset1.zone)
print("Criticality:", asset1.criticality)
print("Energy Types:", asset1.energy_types)
print("Cause Codes:", asset1.cause_codes)
