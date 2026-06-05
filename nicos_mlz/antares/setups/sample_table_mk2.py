description = 'HUBER Sample Table Experimental Chamber 2'

group = 'optional'

tango_base = 'tango://phytron3.antares.frm2.tum.de:10000/box/'

devices = dict(
    stx_mk2 = device('nicos.devices.generic.Axis',
        description = 'Sample Translation X MK2',
        motor = device('nicos.devices.entangle.Motor',
            tangodevice = tango_base + 'phytron1/mot',
            # abslimits = (0, 400),
            pollinterval = 5,
            maxage = 12,
        ),
        precision = 0.01,
    ),
    sty_mk2 = device('nicos.devices.generic.Axis',
        description = 'Sample Translation Y MK2',
        motor = device('nicos.devices.entangle.Motor',
            tangodevice = tango_base + 'phytron2/mot',
            # abslimits = (0, 400),
            pollinterval = 5,
            maxage = 12,
        ),
        precision = 0.01,
    ),
    stz_mk2 = device('nicos.devices.generic.Axis',
        description = 'Sample Translation Z MK2',
        motor = device('nicos.devices.entangle.Motor',
            tangodevice = tango_base + 'phytron3/mot',
            # abslimits = (0, 400),
            pollinterval = 5,
            maxage = 12,
        ),
        precision = 0.01,
    ),
)

monitor_blocks = dict(
   default = Block('HUBER Sample Manipulator MK2',
        [
            BlockRow(
                Field(dev='stx_mk2'),
                Field(dev='sty_mk2'),
                Field(dev='stz_mk2'),
            ),
        ],
        setups=setupname
    ),
)
