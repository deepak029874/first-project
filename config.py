# config.py

DATABASE_CONFIG = {
    'server': 'DEPL-LAP-069',
    'database': 'FTOptix_DB',
    'username': 'sa',
    'password': 'admin@12345',
    'driver': 'ODBC Driver 17 for SQL Server'  # adjust version if needed
}

# Live cards (top row)
TAGS = {
    'kwh': {
        'table': '[PRODUCTION & ENERGY]',
        'column': '[KWH]',
        'label': 'KWH',
        'unit': 'kWh',
        'format': '{:,.2f}'
    },
    'amps': {
        'table': '[PRODUCTION & ENERGY]',
        'column': None,
        'label': 'AMPS',
        'unit': 'A',
        'format': '{:.1f}'
    },
    'voltage': {
        'table': '[PRODUCTION & ENERGY]',
        'column': None,
        'label': 'VOLTAGE',
        'unit': 'V',
        'format': '{:.1f}'
    },
    'tph': {
        'table': '[PRODUCTION & ENERGY]',
        'column': None,
        'label': 'TPH',
        'unit': '',
        'format': '{:.1f}'
    },
    'totalizer': {
        'table': '[PRODUCTION & ENERGY]',
        'column': '[PADDY_TOT]',
        'label': 'TOTALIZER',
        'unit': 'Kg',
        'format': '{:,.2f}'
    },
    'run_hours': {
        'table': '[PRODUCTION & ENERGY]',
        'column': None,
        'label': 'Run Hours',
        'unit': 'hrs',
        'format': '{:.1f}'
    }
}

# Chart & yield related tags
CHART_TAGS = {
    'paddy_total': '[PADDY_TOT]',
    'brown_rice':  '[BROWN_RICE]',
    'head_rice':   '[HEAD_RICE]',
    # Add later when available:
    # 'broken_rice': '[BROKEN_RICE]',
    # 'bran':        '[BRAN]',
}

YIELD_TAGS = CHART_TAGS  # reuse same

ENERGY_TAGS = {
    'kwh': '[KWH]'
}

# Motor table
MOTOR_TABLE = '[FTOptix_DB].[dbo].[MOTORS]'


# Historical / Chart specific tags (same table as dashboard)
HISTORICAL_TAGS = {
    'paddy_total': '[PADDY_TOT]',
    'head_rice':   '[HEAD_RICE]',
    'kwh':         '[KWH]'
}

PRODUCTION_TABLE = '[FTOptix_DB].[dbo].[PRODUCTION & ENERGY]'



# config.py - add or update these at the end

# Motor analysis table
MOTOR_TABLE = '[FTOptix_DB].[dbo].[MOTORS]'

# config.py

# Motor table
MOTOR_TABLE = '[FTOptix_DB].[dbo].[MOTORS]'

# Cumulative run hours columns — add ALL motors you want to show in utilization cards
MOTOR_RUN_TAGS = {
    'M1':   '[M1.CummRunHrMin]',
    'M2':   '[M2.CummRunHrMin]',
    'M3':   '[M3.CummRunHrMin]',
    'M4':   '[M4.CummRunHrMin]',
    'M5':   '[M5.CummRunHrMin]',
    'M6':   '[M6.CummRunHrMin]',
    'M7':   '[M7.CummRunHrMin]',
    'M8':   '[M8.CummRunHrMin]',
    'M9':   '[M9.CummRunHrMin]',
    'M10':  '[M10.CummRunHrMin]',
    'M11':  '[M11.CummRunHrMin]',
    'M12':  '[M12.CummRunHrMin]',
    'M13':  '[M13.CummRunHrMin]',
    'M14':  '[M14.CummRunHrMin]',
    'M15':  '[M15.CummRunHrMin]',
    'M16':  '[M16.CummRunHrMin]',
    'M17':  '[M17.CummRunHrMin]',
    'M18':  '[M18.CummRunHrMin]',
    'M19':  '[M19.CummRunHrMin]',
    'M20':  '[M20.CummRunHrMin]',
    'M21':  '[M21.CummRunHrMin]',
    'M22':  '[M22.CummRunHrMin]',
    'M23':  '[M23.CummRunHrMin]',
    'M24':  '[M24.CummRunHrMin]',
    'M25':  '[M25.CummRunHrMin]',
    'M26':  '[M26.CummRunHrMin]',
    'M27':  '[M27.CummRunHrMin]',
    'M28':  '[M28.CummRunHrMin]',
    'M29':  '[M29.CummRunHrMin]',
    'M30':  '[M30.CummRunHrMin]',
    'M31':  '[M31.CummRunHrMin]',
    'M32':  '[M32.CummRunHrMin]',
    'M33':  '[M33.CummRunHrMin]',
    'M34':  '[M34.CummRunHrMin]',
    'M35':  '[M35.CummRunHrMin]',
    'M36':  '[M36.CummRunHrMin]',
    'M37':  '[M37.CummRunHrMin]',
    'M38':  '[M38.CummRunHrMin]',
    'M39':  '[M39.CummRunHrMin]',
    'M40':  '[M40.CummRunHrMin]',
    'M41':  '[M41.CummRunHrMin]',
    'M42':  '[M42.CummRunHrMin]',
    'M43':  '[M43.CummRunHrMin]',
    'M44':  '[M44.CummRunHrMin]',
    'M45':  '[M45.CummRunHrMin]',
    'M46':  '[M46.CummRunHrMin]',
    'M47':  '[M47.CummRunHrMin]',
    'M48':  '[M48.CummRunHrMin]',
    'M49':  '[M49.CummRunHrMin]',
    'M50':  '[M50.CummRunHrMin]',
    'M51':  '[M51.CummRunHrMin]',
    'M52':  '[M52.CummRunHrMin]',
    'M53':  '[M53.CummRunHrMin]',
    'M54':  '[M54.CummRunHrMin]',
    'M55':  '[M55.CummRunHrMin]',
    'M56':  '[M56.CummRunHrMin]',
    'M57':  '[M57.CummRunHrMin]',
    'M58':  '[M58.CummRunHrMin]',
    'M59':  '[M59.CummRunHrMin]',
    'M60':  '[M60.CummRunHrMin]',
    'M61':  '[M61.CummRunHrMin]',
    'M62':  '[M62.CummRunHrMin]',
    'M631':  '[M631.CummRunHrMin]',   # note: you had M631 → corrected to M63
    'M64':  '[M64.CummRunHrMin]',
    'M65':  '[M65.CummRunHrMin]',
    'M66':  '[M66.CummRunHrMin]',
    'M67':  '[M67.CummRunHrMin]',
    'M68':  '[M68.CummRunHrMin]',
    'M69':  '[M69.CummRunHrMin]',
    'M70':  '[M70.CummRunHrMin]',
    'M71':  '[M71.CummRunHrMin]',
    'M72':  '[M72.CummRunHrMin]',
    'M73':  '[M73.CummRunHrMin]',
    'M74':  '[M74.CummRunHrMin]',
    'M75':  '[M75.CummRunHrMin]',
    'M76':  '[M76.CummRunHrMin]',
    'M77':  '[M77.CummRunHrMin]',
    'M78':  '[M78.CummRunHrMin]',
    'M79':  '[M79.CummRunHrMin]',
    'M80':  '[M80.CummRunHrMin]',
    'M81':  '[M81.CummRunHrMin]',
    'M82':  '[M82.CummRunHrMin]',
    'M83':  '[M83.CummRunHrMin]',
    'M84':  '[M84.CummRunHrMin]',
    'M85':  '[M85.CummRunHrMin]',
    'M86':  '[M86.CummRunHrMin]',
    'M87':  '[M87.CummRunHrMin]',
    'M88':  '[M88.CummRunHrMin]',
    'M89':  '[M89.CummRunHrMin]',
    'M90':  '[M90.CummRunHrMin]',
    'M91':  '[M91.CummRunHrMin]',
    'M92':  '[M92.CummRunHrMin]',
    'M93':  '[M93.CummRunHrMin]',
    'M94':  '[M94.CummRunHrMin]',
    'M95':  '[M95.CummRunHrMin]',
    'M96':  '[M96.CummRunHrMin]',
    'M97':  '[M97.CummRunHrMin]',
    'M98':  '[M98.CummRunHrMin]',
    'M99':  '[M99.CummRunHrMin]',
    'M100': '[M100.CummRunHrMin]',
    'M101': '[M101.CummRunHrMin]',
    'M102': '[M102.CummRunHrMin]',
    'M103': '[M103.CummRunHrMin]',
    'M104': '[M104.CummRunHrMin]',
    'M105': '[M105.CummRunHrMin]',
    'M106': '[M106.CummRunHrMin]',
    'M107': '[M107.CummRunHrMin]',
    'M108': '[M108.CummRunHrMin]',
    'M109': '[M109.CummRunHrMin]',
    'M110': '[M110.CummRunHrMin]',
    'M111': '[M111.CummRunHrMin]',
    'M112': '[M112.CummRunHrMin]',
    'M113': '[M113.CummRunHrMin]',
    'M114': '[M114.CummRunHrMin]',
    'M115': '[M115.CummRunHrMin]',
    'M116': '[M116.CummRunHrMin]',
    'M117': '[M117.CummRunHrMin]',
    'M118': '[M118.CummRunHrMin]',
    'M119': '[M119.CummRunHrMin]',
    'M120': '[M120.CummRunHrMin]',
    'M121': '[M121.CummRunHrMin]',
    'M122': '[M122.CummRunHrMin]',
    'M123': '[M123.CummRunHrMin]',
    'M124': '[M124.CummRunHrMin]',
    'M125': '[M125.CummRunHrMin]',
    'M126': '[M126.CummRunHrMin]',
    'M127': '[M127.CummRunHrMin]',
    'M128': '[M128.CummRunHrMin]',
    'M129': '[M129.CummRunHrMin]',
    'M130': '[M130.CummRunHrMin]',
    'M131': '[M131.CummRunHrMin]',
    'M132': '[M132.CummRunHrMin]',
    'M133': '[M133.CummRunHrMin]',
    'M134': '[M134.CummRunHrMin]',
    'M135': '[M135.CummRunHrMin]',
    'M136': '[M136.CummRunHrMin]',
    'M137': '[M137.CummRunHrMin]',
    'M138': '[M138.CummRunHrMin]',
    'M139': '[M139.CummRunHrMin]',
    'M140': '[M140.CummRunHrMin]',
    'M141': '[M141.CummRunHrMin]',
    'M142': '[M142.CummRunHrMin]',
    'M143': '[M143.CummRunHrMin]',
    'M144': '[M144.CummRunHrMin]',
    'M145': '[M145.CummRunHrMin]',
    'M146': '[M146.CummRunHrMin]',
    'M147': '[M147.CummRunHrMin]',
    'M148': '[M148.CummRunHrMin]',
    'M149': '[M149.CummRunHrMin]',
    'M150': '[M150.CummRunHrMin]',
}

# Fault prefix (used to discover columns dynamically)
MOTOR_FAULT_PREFIX = 'Fault24HR'