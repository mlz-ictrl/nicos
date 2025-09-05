description = 'LakeShore 340 cryo controller for CCR-laue cryostat'

group = 'optional'

includes = ['alias_T']

tango_base = 'tango://lauectrl.laue.frm2.tum.de:10000/laue/ls340/'

devices = dict(
    T_laue = device('nicos.devices.entangle.TemperatureController',
        description = 'CCR laue temperature regulation',
        tangodevice = tango_base + 'control',
        pollinterval = 0.7,
        maxage = 2,
        # abslimits = (0, 325),
    ),
    T_laue_A = device('nicos.devices.entangle.Sensor',
        description = 'laue sensor A',
        tangodevice = tango_base + 'sensa',
        pollinterval = 0.7,
        maxage = 2,
    ),
    T_laue_B = device('nicos.devices.entangle.Sensor',
        description = 'laue sensor B',
        tangodevice = tango_base + 'sensb',
        pollinterval = 0.7,
        maxage = 2,
    ),
    ccrlaue_compressor_switch = device('nicos.devices.entangle.NamedDigitalOutput',
        description = 'laue compressor switch on/off',
        mapping = {
            'off': 0,
            'on': 1,
        },
        tangodevice = tango_base + 'relais1',
    ),
)

alias_config = {
    'T':  {'T_laue': 100},
    'Ts': {'T_laue_B': 100, 'T_laue_A': 90},
}
