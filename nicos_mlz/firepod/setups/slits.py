description = 'Sample Slit'

group = 'lowlevel'

tango_base = 'tango://motorbox02.firepod.frm2.tum.de:10000/box/'

devices = dict(
    ss_w = device('nicos.devices.generic.Axis',
        visibility = (),
        precision = 0.1,
        motor = device('nicos.devices.entangle.Motor',
            tangodevice = tango_base + 'sampleslitw/motor'
        ),
    ),
    ss_h = device('nicos.devices.generic.Axis',
        visibility = (),
        precision = 0.1,
        motor = device('nicos.devices.entangle.Motor',
            tangodevice = tango_base + 'sampleslith/motor'
        ),
    ),
    slit = device('nicos.devices.generic.TwoAxisSlit',
        description = 'sample slit',
        horizontal = 'ss_w',
        vertical = 'ss_h',
        pollinterval = 5,
        maxage = 10,
    ),
)
