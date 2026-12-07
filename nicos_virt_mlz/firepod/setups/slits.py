description = 'Sample Slit'

group = 'lowlevel'

devices = dict(
    ss_w = device('nicos.devices.generic.Axis',
        visibility = (),
        precision = 0.1,
        motor = device('nicos.devices.generic.VirtualMotor',
            abslimits = (0, 20),
            speed = 1.0,
            unit = 'mm',
        ),
    ),
    ss_h = device('nicos.devices.generic.Axis',
        visibility = (),
        precision = 0.1,
        motor = device('nicos.devices.generic.VirtualMotor',
            abslimits = (0, 40),
            speed = 1.0,
            unit = 'mm',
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
