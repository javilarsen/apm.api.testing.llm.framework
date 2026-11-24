# config/uom_config.py

# Categorías válidas y sus unidades permitidas (incluyendo "" para casos "::%" o "::")
VALID_UOM_BY_CATEGORY: dict[str, set[str]] = {
    "": {"", "%"},
    "TEMPERATURE": {"K", "F", "C", "R"},
    "PRESSURE": {
        "N/sqm", "psia", "atm", "lbf/sqft", "bar", "torr", "in-water",
        "kg/sqcm", "mmHg", "kPa", "mm-water", "mbar", "psig", "atmg",
        "barg", "kg/sqcmg", "lb/ft-sqsec", "kg/m-sqsec", "Pa", "MPa",
        "Pag", "kPag", "MPag", "mbarg", "in-Hg", "mmHg-vac", "in-Hg-vac",
        "in-water-60F", "in-water-vac", "in-water-60F-vac", "in-water-g",
        "in-water-60F-g", "mm-water-g", "mm-water-60F-g", "psi",
        "mm-water-60F", "bara",
    },
    "PDROP": {
        "N/sqm", "psi", "atm", "lbf/sqft", "bar", "torr", "in-water",
        "kg/sqcm", "mmHg", "kPa", "mm-water", "mbar", "in-water-60F",
        "in-Hg", "lb/ft-sqsec", "kg/m-sqsec", "Pa", "MPa", "psia",
        "mm-water-60F",
    },
    "DESIGN-PRES": {
        "N/sqm-gauge", "psig", "barg", "lbf/sqft-gauge", "kPa-gauge",
        "mPa-gauge",
    },
    "VOLUME-FLOW": {
        "cum/sec", "cuft/hr", "l/min", "gal/min", "gal/hr", "bbl/day",
        "cum/hr", "cuft/min", "bbl/hr", "cuft/sec", "cum/day", "cum/year",
        "l/hr", "kbbl/day", "MMcuft/hr", "MMcuft/day", "Mcuft/day", "l/sec",
        "l/day", "cum/min", "kcum/sec", "kcum/hr", "kcum/day", "Mcum/sec",
        "Mcum/hr", "Mcum/day", "ACFM", "cuft/day", "Mcuft/min", "Mcuft/hr",
        "MMcuft/hr", "Mgal/min", "MMgal/min", "Mgal/hr", "MMgal/hr",
        "Mbbl/hr", "MMbbl/hr", "Mbbl/day", "MMbbl/day", "cum/oper-year",
    },
    "VELOCITY": {
        "m/sec", "ft/sec", "mile/hr", "km/hr", "ft/min", "mm/day",
        "mm/hr", "mm/day30", "in/day",
    },
    "FREQUENCY": {
        "Hz", "rpm", "rad/sec", "rps", "krpm", "MMrpm", "rph",
    },
    "VOLTAGE": {"volt", "kvolt", "mvolt"},
    "CURRENT": {"amp", "mamp", "kamp"},
    "POWER": {
        "Watt", "hp", "kW", "Btu/hr", "cal/sec", "ft-lbf/sec", "MW",
        "GW", "MJ/hr", "kcal/hr", "Gcal/hr", "MMBtu/hr", "MBtu/hr", "Mhp",
    },
    "HEAD": {
        "J/kg", "ft-lbf/lb", "m-kgf/kg", "sqm/sqsec", "inch", "ft",
        "meter", "kJ/kg", "km-kgf/kg", "Mft", "MJ/kg", "Mft-lbf/lb",
        "ft-head", "meter-head", "inch-head",
    },
    "ENERGY-PRICE": {
        "$/J", "$/Btu", "$/cal", "$/kcal", "$/kWhr", "$/ft-lbf", "$/Gcal",
        "$/MMBtu", "$/hp-hr", "$/MBtu", "$/kJ", "$/MJ", "$/GJ", "$/N-m",
        "$/Mcal",
    },
}

# Pistas por nombre de variable/sensor -> categorías UoM permitidas
VARIABLE_CATEGORY_HINTS: dict[str, set[str]] = {
    "temperature": {"TEMPERATURE"},
    "temp": {"TEMPERATURE"},
    "pressure": {"PRESSURE", "PDROP", "DESIGN-PRES"},
    "flow": {"VOLUME-FLOW"},
    "vibration": {"VELOCITY"},
    "speed": {"FREQUENCY", "VELOCITY"},
    "voltage": {"VOLTAGE"},
    "current": {"CURRENT"},
    "power": {"POWER"},
    "head": {"HEAD"},
    "efficiency": {""},
    "running": {""},
    "load": {"", "POWER"},
}