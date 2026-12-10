description = 'PGAA setup with XYZOmega sample table'

group = 'basic'

sysconfig = dict(
    datasinks = ['mcasink', 'chnsink', 'csvsink', 'livesink']
)

includes = [
    'system',
    'reactor',
    'nl4b',
    'pressure',
    'sampletable',
    'pilz',
    'detector',
    'collimation',
]

devices = dict(
    mcasink = device('nicos_mlz.pgaa.datasinks.MCASink',
        detectors = ['_35p', 'LEGe'],
    ),
    chnsink = device('nicos_mlz.pgaa.datasinks.CHNSink',
        detectors = ['_35p', 'LEGe'],
    ),
    csvsink = device('nicos_mlz.pgaa.datasinks.CSVDataSink'),
)

startupcode = """
SetDetectors('_35p', 'LEGe')
SetEnvironment(chamber_pressure)
printinfo("============================================================")
printinfo("Welcome to the NICOS PGAI demo setup.")
printinfo("============================================================")
"""
